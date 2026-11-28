"""Deterministic synthetic fixtures for the app contract."""

import pandas as pd

from .api import SimulationResult
from .models import _placeholder_caveat, _resource_ranges, _overlap_resource_ranges
from ._loader import assumptions

_COUNTRIES = (
    (1, "Example A", "High income", -3.0, 1.0, 9.0, 40.0, 35.0, "Recovered", 1),
    (2, "Example B", "High income", 12.0, -2.0, 16.0, 62.0, 55.0, "Partial", 2),
    (3, "Example C", "Upper middle income", 24.0, -7.0, 24.0, 80.0, 76.0, "Not recovered", 1),
)


def get_scorecard(income_group=None):
    frame = pd.DataFrame(_COUNTRIES, columns=[
        "country_id", "country_name", "income_group", "wait_change_pct",
        "ed_gap_pts", "icu_shock_pts", "strain_index_latest",
        "workforce_pressure_latest", "recovery_status", "rank_in_income_group",
    ])
    if income_group is not None:
        frame = frame.loc[frame["income_group"].eq(income_group)]
    return frame.reset_index(drop=True)


def get_drivers():
    return pd.DataFrame([{
        "term": "vacancy_rate_pct", "coef": 0.4, "ci_low": 0.1,
        "ci_high": 0.7, "p_value": 0.02, "n_obs": 96,
        "interpretation_text": "Synthetic fixture for an association with waiting time.",
    }])


def run_stress_test(shock_scale, strain_threshold, country_ids=None):
    if strain_threshold is None:
        strain_threshold = assumptions()["strain_threshold_icu_pct"]["value"]
    scorecard = get_scorecard()
    if country_ids is not None:
        scorecard = scorecard.loc[scorecard["country_id"].isin(country_ids)]
    peak_icu = (65 + scorecard["icu_shock_pts"] * shock_scale).clip(0, 100)
    return scorecard[["country_id", "country_name"]].assign(
        peak_icu_pct=peak_icu,
        breaches_threshold=peak_icu.gt(strain_threshold) & (shock_scale > 0),
        quarters_to_recover=(peak_icu.sub(strain_threshold).clip(lower=0) / 5)
        .round().astype(int),
        peak_wait_weeks=(8 + scorecard["icu_shock_pts"] * shock_scale / 4)
        .clip(lower=0),
    ).reset_index(drop=True)


def get_waste_lens(country_id=None):
    config = assumptions()
    frame = get_scorecard()[["country_id", "country_name"]].assign(
        avoidable_bed_days_los=100.0, avoidable_bed_days_readmit=20.0,
        supply_stress_risk=60.0, procurement_exposure_pct=15.0,
    )
    for key, (low, high) in _overlap_resource_ranges(100.0, 20.0, 1000.0, config).items():
        frame[f"{key}_low"] = low
        frame[f"{key}_high"] = high
    frame["label"] = "modelled estimate"
    frame.attrs["caveats"] = ["synthetic data", "modelled estimate", *_placeholder_caveat(config)]
    if country_id is not None:
        frame = frame.loc[frame["country_id"].eq(country_id)]
    return frame.reset_index(drop=True)


def run_simulation(country_id, levers):
    country = get_scorecard().set_index("country_id").loc[country_id]
    baseline = {
        "wait_weeks": 10.0,
        "strain_index": float(country["strain_index_latest"]),
        "bed_days_used": 1000.0,
    }
    staffing = levers["nurses_pct"] + levers["doctors_pct"]
    usage = 100 * levers["los_days_delta"] + 10 * levers["readmission_pts_delta"]
    scenario = {
        "wait_weeks": max(0, baseline["wait_weeks"] + usage / 100 - staffing / 10),
        "strain_index": min(100, max(0, baseline["strain_index"] + usage / 25
                                     - staffing / 2 - levers["spend_pct"] / 4)),
        "bed_days_used": max(0, baseline["bed_days_used"] + usage),
    }
    delta = {key: scenario[key] - baseline[key] for key in baseline}
    return SimulationResult(
        country_id=country_id, levers=levers, baseline=baseline, scenario=scenario,
        delta=delta, bed_days_freed=max(0, -delta["bed_days_used"]),
        resource_ranges=_resource_ranges(max(0, -delta["bed_days_used"]), assumptions()),
        caveats=["synthetic data", "modelled estimate", "association, not causation",
                 *_placeholder_caveat(assumptions())],
    )



def get_backtest():
    """Return a synthetic example of the benchmark output."""
    return pd.DataFrame([{
        "model": "naive_last_year", "split": "synthetic split",
        "mae": 1.0, "rmse": 1.2, "beats_naive": False,
    }])
