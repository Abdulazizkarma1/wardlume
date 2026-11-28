"""Load country tables and build a private population-weighted raw fallback."""

from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
WORKFORCE = ["doctors_per_1000", "nurses_per_1000", "vacancy_rate_pct", "burnout_index"]
METADATA = ["country_id", "iso3", "country_name", "income_group", "who_region", "is_eu_member"]


def assumptions():
    """Read the shared model assumptions."""
    return yaml.safe_load((ROOT / "config" / "assumptions.yaml").read_text())


def read_csv(path):
    """Read case CSVs with or without a UTF-8 BOM."""
    return pd.read_csv(path, encoding="utf-8-sig")


def raw(name):
    return read_csv(DATA / "raw" / f"{name}.csv")


def quarter_key(series):
    return series.str.replace(r"[^0-9Q]", "", regex=True)


def period(frame, name, config):
    bounds = config[name]
    return frame.loc[frame.year_quarter.between(bounds["start"], bounds["end"])]


def _weighted(frame, keys, metrics):
    weights = frame.population_thousands
    groups = [frame[key] for key in keys]
    totals = frame[metrics].mul(weights, axis=0).groupby(groups).sum()
    return totals.div(weights.groupby(groups).sum(), axis=0).reset_index()


def raw_tables(config):
    """Aggregate regional performance quarterly and match survey year to quarter."""
    keys = ["system_id", "country_id"]
    regions = raw("health_system")[keys + ["population_thousands"]]
    countries = raw("country")[METADATA]
    dates = raw("date")[["date_id", "year", "year_quarter", "pandemic_phase"]]
    perf = raw("fact_health_performance").drop(columns="perf_id", errors="ignore")
    metrics = list(perf.columns.difference(keys + ["date_id"], sort=False))
    perf = perf.merge(regions, on=keys, validate="many_to_one")
    workforce = raw("workforce").rename(columns={"survey_year": "year"})
    workforce = workforce.merge(regions, on=keys, validate="many_to_one")
    staff = _weighted(workforce, ["country_id", "year"], WORKFORCE)
    quarter = _weighted(perf, ["country_id", "date_id"], metrics)
    quarter = quarter.merge(dates, on="date_id", validate="many_to_one")
    quarter["year_quarter"] = quarter_key(quarter.year_quarter)
    quarter = quarter.merge(staff, on=["country_id", "year"], validate="many_to_one")
    quarter = quarter.merge(countries, on="country_id", validate="many_to_one")
    baseline = period(quarter, "baseline_period", config).groupby("country_id").elective_wait_weeks.mean()
    relative_wait = (quarter.elective_wait_weeks / quarter.country_id.map(baseline) - 1) * 100
    quarter["strain_index"] = (
        quarter.icu_occupancy_pct + (100 - quarter.ed_4hr_pct) + relative_wait.clip(0, 100)
    ) / 3
    quarter["workforce_pressure_index"] = (quarter.vacancy_rate_pct + quarter.burnout_index) / 2
    annual_metrics = metrics + WORKFORCE + ["strain_index", "workforce_pressure_index"]
    annual = quarter.groupby(["country_id", "year"], as_index=False)[annual_metrics].mean()
    annual = annual.merge(countries, on="country_id", validate="many_to_one")
    annual_staff = WORKFORCE + ["workforce_pressure_index"]
    quarter = quarter.rename(columns={name: f"{name}_annual" for name in annual_staff})
    return annual, quarter


def tables(config):
    """Prefer the Data Lead's tables when the pair is available."""
    # TODO: Remove the raw fallback after the processed tables are distributed.
    paths = [DATA / "processed" / f"country_{grain}.csv" for grain in ("year", "quarter")]
    if all(path.is_file() for path in paths):
        annual, quarter = (read_csv(path) for path in paths)
        quarter["year_quarter"] = quarter_key(quarter.year_quarter)
        if "year" not in quarter:
            quarter["year"] = quarter.year_quarter.str[:4].astype(int)
        return annual, quarter
    return raw_tables(config)


def respiratory_quarters(quarter, config):
    """Supplement the processed schema with population-weighted respiratory data."""
    if "respiratory_illness_pct" in quarter:
        return quarter
    _, raw_quarter = raw_tables(config)
    keys = ["country_id", "year_quarter"]
    return quarter.merge(raw_quarter[keys + ["respiratory_illness_pct"]], on=keys, validate="one_to_one")


def population_thousands():
    """Return country population for the bed-day denominator."""
    if (DATA / "raw" / "country.csv").is_file():
        return raw("country").set_index("country_id").population_millions * 1000
    path = DATA / "processed" / "country_year.csv"
    annual = read_csv(path)
    if "population_thousands" not in annual:
        raise FileNotFoundError("Waste estimates need raw country.csv or processed population_thousands.")
    return annual.sort_values("year").drop_duplicates("country_id", keep="last").set_index("country_id").population_thousands
