"""Country recovery, drivers, and scenarios for the synthetic WardLume case."""

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.metrics import mean_absolute_error, mean_squared_error

from . import _loader as loader

SCORECARD = [
    "country_id", "country_name", "income_group", "wait_change_pct", "ed_gap_pts",
    "icu_shock_pts", "strain_index_latest", "workforce_pressure_latest",
    "recovery_status", "rank_in_income_group",
]
DRIVERS = ["term", "coef", "ci_low", "ci_high", "p_value", "n_obs", "interpretation_text"]
BACKTEST = ["model", "split", "mae", "rmse", "beats_naive"]
STRESS = [
    "country_id", "country_name", "peak_icu_pct", "breaches_threshold",
    "quarters_to_recover", "peak_wait_weeks",
]
WASTE = [
    "country_id", "country_name", "avoidable_bed_days_los", "avoidable_bed_days_readmit",
    "supply_stress_risk", "procurement_exposure_pct", "energy_kwh_low", "energy_kwh_high",
    "water_m3_low", "water_m3_high", "waste_kg_low", "waste_kg_high", "label",
]
PREDICTORS = [
    "log_spend", "nurses_per_1000", "doctors_per_1000", "vacancy_rate_pct",
    "burnout_index", "avg_length_of_stay_days", "beds_per_1000",
]
OUTCOMES = ["elective_wait_weeks", "ed_4hr_pct"]
SHOCK_METRICS = ["icu_occupancy_pct", *OUTCOMES]
LEVER_KEYS = ["nurses_pct", "doctors_pct", "los_days_delta", "readmission_pts_delta", "spend_pct"]


def _latest(annual, config):
    return annual.loc[annual.year.eq(config["latest_year"]["value"])].set_index("country_id")


def _baseline(quarter, config, columns):
    return loader.period(quarter, "baseline_period", config).groupby("country_id")[columns].mean()


def get_scorecard(income_group=None):
    """Load the official scorecard or compute it following the shared contract."""
    path = loader.DATA / "processed" / "country_scorecard.csv"
    if path.is_file():
        frame = loader.read_csv(path)
    else:
        config = loader.assumptions()
        annual, quarter = loader.tables(config)
        latest = _latest(annual, config)
        baseline = _baseline(quarter, config, SHOCK_METRICS)
        acute = loader.period(quarter, "acute_period", config).groupby("country_id").icu_occupancy_pct.mean()
        frame = latest[["country_name", "income_group"]].assign(
            wait_change_pct=(latest.elective_wait_weeks / baseline.elective_wait_weeks - 1) * 100,
            ed_gap_pts=latest.ed_4hr_pct - baseline.ed_4hr_pct,
            icu_shock_pts=acute - baseline.icu_occupancy_pct,
            strain_index_latest=latest.strain_index,
            workforce_pressure_latest=latest.workforce_pressure_index,
        ).reset_index()
        limits = config["recovery_thresholds"]
        recovered = (
            frame.wait_change_pct.le(limits["recovered_wait_pct"])
            & frame.ed_gap_pts.ge(-limits["recovered_ed_gap_pts"])
        )
        partial = frame.wait_change_pct.le(limits["partial_wait_pct"])
        frame["recovery_status"] = np.select(
            [recovered, partial], ["Recovered", "Partial"], default="Not recovered",
        )
        frame["_priority"] = np.select([recovered, partial], [0, 1], default=2)
        frame = frame.sort_values(
            ["income_group", "_priority", "strain_index_latest", "country_id"],
        )
        frame["rank_in_income_group"] = frame.groupby("income_group").cumcount() + 1
    if income_group is not None:
        frame = frame.loc[frame.income_group.eq(income_group)]
    return frame[SCORECARD].reset_index(drop=True)


def _predictors(frame):
    return frame.assign(log_spend=np.log(frame.health_spend_per_capita_usd))


def _panel(frame, outcome):
    terms = " + ".join(PREDICTORS)
    return smf.ols(f"{outcome} ~ {terms} + C(country_id) + C(year)", data=frame).fit(
        cov_type="cluster", cov_kwds={"groups": frame.country_id}, use_t=True,
    )


def _driver_rows(result, outcome, method, terms, alpha):
    intervals = result.conf_int(alpha)
    for term in terms:
        low, high = intervals.loc[term]
        coef = result.params[term]
        direction = "higher" if coef > 0 else "lower"
        text = f"Higher {term} is linked to {direction} {outcome} in the synthetic case."
        if low <= 0 <= high:
            text = f"There is no clear evidence that {term} is linked to {outcome} (interval includes zero)."
        yield (f"{method} | {outcome} | {term}", coef, low, high, result.pvalues[term],
               int(result.nobs), text)


def get_drivers():
    """Fit two country/year fixed-effect panels and income-adjusted 2024 checks."""
    config = loader.assumptions()
    annual, _ = loader.tables(config)
    frame = _predictors(annual)
    latest = _latest(frame, config).reset_index()
    alpha = config["confidence_alpha"]["value"]
    rows = []
    for outcome in OUTCOMES:
        rows.extend(_driver_rows(_panel(frame, outcome), outcome, "Panel", PREDICTORS, alpha))
        for term in PREDICTORS:
            check = smf.ols(f"{outcome} ~ {term} + C(income_group)", data=latest).fit(
                cov_type="HC3", use_t=True,
            )
            rows.extend(_driver_rows(check, outcome, "Income-adjusted 2024", [term], alpha))
    return pd.DataFrame(rows, columns=DRIVERS)


def get_backtest():
    """Evaluate fixed-origin wait forecasts without held-out inputs or year effects."""
    config = loader.assumptions()
    annual, _ = loader.tables(config)
    frame = _predictors(annual)
    rows = []
    outcome = OUTCOMES[0]
    for cutoff in config["backtest_cutoffs"]["value"]:
        training = frame.loc[frame.year.le(cutoff)]
        holdout = frame.loc[frame.year.gt(cutoff)]
        latest = training.loc[training.year.eq(cutoff)].set_index("country_id")
        prior = training.loc[training.year.eq(cutoff - 1)].set_index("country_id")
        last = holdout.country_id.map(latest[outcome])
        trend = holdout.country_id.map(latest[outcome] - prior[outcome])
        change = latest[PREDICTORS] - prior[PREDICTORS]
        fit = _panel(training, outcome)
        driver_trend = holdout.country_id.map(change @ fit.params[PREDICTORS])
        years_ahead = holdout.year - cutoff
        predictions = {
            "naive_last_year": last,
            "naive_trend": (last + years_ahead * trend).clip(lower=0),
            "panel_driver_trend": (last + years_ahead * driver_trend).clip(lower=0),
        }
        baseline_mae = mean_absolute_error(holdout[outcome], last)
        first_year, last_year = cutoff + 1, frame.year.max()
        years = str(first_year) if first_year == last_year else f"{first_year}–{last_year}"
        split = f"train through {cutoff}; test {years}"
        for name, predicted in predictions.items():
            mae = mean_absolute_error(holdout[outcome], predicted)
            rmse = mean_squared_error(holdout[outcome], predicted) ** 0.5
            rows.append((name, split, mae, rmse, mae < baseline_mae))
    return pd.DataFrame(rows, columns=BACKTEST)


def _recovery_quarters(history, baseline, adverse, shock_scale, config):
    """Replay observed improvement and extrapolate the post-acute linear slope."""
    if shock_scale == 0 or not adverse.any():
        return 0
    limits = config["recovery_thresholds"]
    tolerance = np.array([
        0, baseline.loc["elective_wait_weeks"] * limits["recovered_wait_pct"] / 100,
        limits["recovered_ed_gap_pts"],
    ])
    sign = np.array([1, 1, -1])
    gaps = (history[SHOCK_METRICS].to_numpy() - baseline.to_numpy()) * sign
    observed_acute_peak = adverse.to_numpy()
    active = observed_acute_peak > 0
    horizon = config["recovery_horizon_quarters"]["value"]
    if not len(gaps):
        return horizon
    scenario = gaps + (shock_scale - 1) * observed_acute_peak
    for index, gap in enumerate(scenario[:horizon], start=1):
        if np.all(gap[active] <= tolerance[active]):
            return index
    if len(scenario) < 2 or len(scenario) >= horizon:
        return horizon
    time = np.arange(len(scenario))
    slopes = np.polyfit(time, scenario, 1)[0]
    for step in range(1, horizon - len(scenario) + 1):
        gap = scenario[-1] + step * slopes
        if np.all(gap[active] <= tolerance[active]):
            return len(scenario) + step
    return horizon


def run_stress_test(shock_scale=1.0, strain_threshold=None, country_ids=None):
    """Replay historical country-specific adverse peaks at a chosen scale."""
    if not np.isfinite(shock_scale) or shock_scale < 0:
        raise ValueError("shock_scale must be finite and nonnegative.")
    config = loader.assumptions()
    if strain_threshold is None:
        strain_threshold = config["strain_threshold_icu_pct"]["value"]
    if not 0 <= strain_threshold <= 100:
        raise ValueError("strain_threshold must be between 0 and 100.")
    _, quarter = loader.tables(config)
    if country_ids is not None:
        missing = set(country_ids) - set(quarter.country_id)
        if missing:
            raise ValueError(f"Unknown country IDs: {sorted(missing)}")
        quarter = quarter.loc[quarter.country_id.isin(country_ids)]
    rows = []
    for country_id, group in quarter.groupby("country_id"):
        baseline = loader.period(group, "baseline_period", config)[SHOCK_METRICS].mean()
        acute = loader.period(group, "acute_period", config)[SHOCK_METRICS]
        peak = pd.Series([acute.icu_occupancy_pct.max(), acute.elective_wait_weeks.max(),
                          acute.ed_4hr_pct.min()], index=SHOCK_METRICS)
        adverse = ((peak - baseline) * [1, 1, -1]).clip(lower=0)
        icu = min(100, baseline.icu_occupancy_pct + shock_scale * adverse.icu_occupancy_pct)
        wait = baseline.elective_wait_weeks + shock_scale * adverse.elective_wait_weeks
        history = group.loc[group.year_quarter.gt(config["acute_period"]["end"])]
        recover = _recovery_quarters(history.sort_values("year_quarter"), baseline, adverse,
                                     shock_scale, config)
        rows.append((country_id, group.country_name.iloc[0], icu,
                     shock_scale > 0 and icu > strain_threshold, recover, wait))
    return pd.DataFrame(rows, columns=STRESS).astype({"breaches_threshold": bool})


def _bed_days(latest, config):
    population = loader.population_thousands().reindex(latest.index)
    occupancy = config["occupancy_proxy"]["value"]
    return latest.beds_per_1000 * population * config["days_per_year"]["value"] * latest[occupancy] / 100


def _resource_ranges(bed_days, config):
    return {
        key: (bed_days * factor["low"], bed_days * factor["high"])
        for key, factor in config["conversion_factors"].items()
    }


def _overlap_resource_ranges(los, readmit, used, config):
    """Illustrative resource bounds under unknown overlap."""
    lower = np.minimum(np.maximum(los, readmit), used)
    upper = np.minimum(los + readmit, used)

    return {
        key: (
            lower * factor["low"],
            upper * factor["high"],
        )
        for key, factor in config["conversion_factors"].items()
    }


def _placeholder_caveat(config):
    if any(not factor["verified"] for factor in config["conversion_factors"].values()):
        return ["conversion factors are unverified placeholders"]
    return []


def get_waste_lens(country_id=None):
    """Estimate scenario exposure and resource ranges from synthetic proxies."""
    config = loader.assumptions()
    annual, quarter = loader.tables(config)
    quarter = loader.respiratory_quarters(quarter, config)
    latest = _latest(annual, config)
    used = _bed_days(latest, config)
    metrics = ["avg_length_of_stay_days", "readmission_30d_pct"]
    peer = latest.groupby("income_group")[metrics].transform(
        "quantile", config["peer_quantile"]["value"],
    )
    gap = (latest[metrics] - peer).clip(lower=0)
    los = gap.avg_length_of_stay_days / latest.avg_length_of_stay_days * used
    readmit = gap.readmission_30d_pct / 100 * used
    proxies = ["icu_occupancy_pct", "respiratory_illness_pct"]
    baseline = _baseline(quarter, config, proxies)
    peak = loader.period(quarter, "acute_period", config).groupby("country_id")[proxies].max()
    adverse = (peak - baseline).clip(lower=0)
    risk = pd.DataFrame({
        "icu": adverse.icu_occupancy_pct,
        "respiratory": adverse.respiratory_illness_pct,
        "low_spend": -latest.health_spend_per_capita_usd,
    })
    weights = config["supply_stress_weights"]
    peer_ranks = risk.groupby(latest.income_group).rank(pct=True)
    score = sum(peer_ranks[key] * weights[key] for key in risk.columns) * 100
    post = quarter.loc[quarter.year.ge(config["post_year_start"]["value"])]
    post_icu = post.groupby("country_id").icu_occupancy_pct.mean()
    exposure = (1 - post_icu / peak.icu_occupancy_pct).clip(lower=0) * 100
    result = latest[["country_name"]].assign(
        avoidable_bed_days_los=los, avoidable_bed_days_readmit=readmit,
        supply_stress_risk=score, procurement_exposure_pct=exposure,
        label="modelled estimate",
    )
    ranges = _overlap_resource_ranges(los, readmit, used, config)
    for key, (low, high) in ranges.items():
        result[f"{key}_low"] = low
        result[f"{key}_high"] = high
    result.attrs["caveats"] = [
        "synthetic data",
        "modelled estimate",
        "ICU occupancy is a proxy for general bed occupancy",
        "peer benchmark gaps are not clinically validated savings",
        "resource ranges include overlap and conversion-factor sensitivity",
        *_placeholder_caveat(config),
    ]
    if country_id is not None:
        result = result.loc[result.index == country_id]
    return result.reset_index()[WASTE]


def _bounded_bed_days(used, fraction, capacity):
    """Constrain occupied bed-days and report excess demand."""
    requested = used * (1 + fraction)
    occupied = float(np.clip(requested, 0, capacity))
    excess = float(max(0, requested - capacity))
    return occupied, excess


def run_simulation(country_id, levers):
    """Apply wait associations and signed length-of-stay/readmission adjustments."""
    from .api import SimulationResult

    config = loader.assumptions()
    annual, quarter = loader.tables(config)
    latest = _latest(annual, config)
    row = latest.loc[country_id]
    minimum_los = min(
        row.avg_length_of_stay_days,
        config["minimum_los_days"]["value"],
    )
    los = max(
        minimum_los,
        row.avg_length_of_stay_days + levers["los_days_delta"],
    )
    readmit = float(np.clip(row.readmission_30d_pct + levers["readmission_pts_delta"], 0, 100))
    changes = pd.Series({
        "nurses_per_1000": row.nurses_per_1000 * max(-1, levers["nurses_pct"] / 100),
        "doctors_per_1000": row.doctors_per_1000 * max(-1, levers["doctors_pct"] / 100),
        "log_spend": np.log1p(levers["spend_pct"] / 100),
        "avg_length_of_stay_days": los - row.avg_length_of_stay_days,
    })
    fit = _panel(_predictors(annual), OUTCOMES[0])
    wait_change = float(changes @ fit.params[changes.index])
    coefficient_bounds = fit.conf_int(config["confidence_alpha"]["value"]).loc[changes.index]
    contributions = coefficient_bounds.mul(changes, axis=0)
    wait_range = [
        max(0, row.elective_wait_weeks + bound)
        for bound in (contributions.min(axis=1).sum(), contributions.max(axis=1).sum())
    ]
    used = float(_bed_days(latest, config).loc[country_id])

    capacity = float(
        row.beds_per_1000
        * loader.population_thousands().loc[country_id]
        * config["days_per_year"]["value"]
    )
    fraction = ((los - row.avg_length_of_stay_days) / row.avg_length_of_stay_days
                + (readmit - row.readmission_30d_pct) / 100)
    baseline = dict(wait_weeks=float(row.elective_wait_weeks), strain_index=float(row.strain_index),
                    bed_days_used=used)
    scenario_wait = max(0, baseline["wait_weeks"] + wait_change)
    reference_wait = _baseline(quarter, config, ["elective_wait_weeks"]).loc[country_id, "elective_wait_weeks"]

    def strain_for_wait(wait):
        shift = (wait - baseline["wait_weeks"]) / reference_wait * 100
        return float(np.clip(baseline["strain_index"] + shift * config["strain_wait_weight"]["value"], 0, 100))

    occupied, excess = _bounded_bed_days(
        used, fraction, capacity
    )

    scenario = dict(
        wait_weeks=scenario_wait,
        strain_index=strain_for_wait(scenario_wait),
        bed_days_used=occupied,
    )
    delta = {key: scenario[key] - baseline[key] for key in baseline}
    freed = max(0, -delta["bed_days_used"])
    strain_range = [strain_for_wait(value) for value in wait_range]
    caveats = [
        "association, not causation", "synthetic data", "modelled estimate",
        *_placeholder_caveat(config),
        f"Coefficient-bound sensitivity: wait {wait_range[0]:.2f}–{wait_range[1]:.2f} weeks; "
        f"strain {strain_range[0]:.2f}–{strain_range[1]:.2f} points. These are not prediction intervals.",
    ]
    caveats.extend([
        "ICU occupancy is a proxy for general bed occupancy",
        "Length-of-stay and readmission effects use an additive approximation and may overlap",
        "Intervention limits are illustrative, not clinically validated",
        "Resource reductions are hypothetical, not realised savings",
    ])

    if excess > 0:
        caveats.append(
            f"Capacity constraint activated: {excess:,.0f} "
            "modelled bed-days above available capacity; "
            "this may indicate unmet demand."
        )

    return SimulationResult(country_id, levers, baseline, scenario, delta, freed,
                            _resource_ranges(freed, config), caveats)
