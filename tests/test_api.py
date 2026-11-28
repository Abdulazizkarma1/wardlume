"""Check the public API against the real synthetic case and the mock backend."""

import pandas as pd
import pytest

from wardlume import _loader as loader
from wardlume import api


CONTRACTS = {
    "get_scorecard": (
        "country_id country_name income_group wait_change_pct ed_gap_pts icu_shock_pts "
        "strain_index_latest workforce_pressure_latest recovery_status rank_in_income_group"
    ),
    "get_drivers": "term coef ci_low ci_high p_value n_obs interpretation_text",
    "get_backtest": "model split mae rmse beats_naive",
    "run_stress_test": (
        "country_id country_name peak_icu_pct breaches_threshold quarters_to_recover peak_wait_weeks"
    ),
    "get_waste_lens": (
        "country_id country_name avoidable_bed_days_los avoidable_bed_days_readmit "
        "supply_stress_risk procurement_exposure_pct energy_kwh_low energy_kwh_high "
        "water_m3_low water_m3_high waste_kg_low waste_kg_high label"
    ),
}


@pytest.fixture
def case(monkeypatch):
    monkeypatch.delenv("WARDLUME_MOCK", raising=False)
    if not (loader.DATA / "raw" / "fact_health_performance.csv").is_file():
        pytest.skip("Put the five supplied synthetic case CSVs in data/raw/.")


@pytest.mark.parametrize("name", CONTRACTS)
def test_mock_contract(name, monkeypatch):
    monkeypatch.setenv("WARDLUME_MOCK", "1")
    _assert_frame(getattr(api, name)(), CONTRACTS[name])


@pytest.mark.parametrize("name", CONTRACTS)
def test_case_contract(name, case, monkeypatch):
    actual = getattr(api, name)()
    _assert_frame(actual, CONTRACTS[name])
    monkeypatch.setenv("WARDLUME_MOCK", "1")
    assert list(actual) == list(getattr(api, name)())


def _assert_frame(frame, contract):
    assert isinstance(frame, pd.DataFrame)
    assert list(frame) == contract.split()
    assert len(frame)
    assert not frame.isna().any().any()


def test_scorecard_and_case_sanity(case):
    scorecard = api.get_scorecard()
    assert len(scorecard) == scorecard.country_id.nunique() == 32
    high = api.get_scorecard("High income")
    assert 0 < len(high) < 32
    assert set(high.income_group) == {"High income"}
    waits = scorecard.set_index("country_name").wait_change_pct
    assert waits["United Kingdom"] == pytest.approx(94, abs=3)
    assert waits["Germany"] == pytest.approx(-1, abs=2)
    config = loader.assumptions()
    year, quarter = loader.tables(config)
    assert len(year) == 224
    for period, expected in [("baseline_period", 72), ("acute_period", 82)]:
        frame = loader.period(quarter, period, config)
        mean = frame.groupby("country_id").icu_occupancy_pct.mean().mean()
        assert mean == pytest.approx(expected, abs=2)


def test_zero_shock(case):
    config = loader.assumptions()
    _, quarter = loader.tables(config)
    requested = [1, 4]
    out = api.run_stress_test(0, strain_threshold=1, country_ids=requested)
    assert set(out.country_id) == set(requested)
    assert not out.breaches_threshold.any()
    assert out.quarters_to_recover.eq(0).all()
    baseline = loader.period(quarter, "baseline_period", config).groupby("country_id").icu_occupancy_pct.mean()
    assert out.peak_icu_pct.to_list() == pytest.approx(baseline.loc[out.country_id].to_list())
    assert api.run_stress_test(country_ids=[]).empty


def test_estimates_carry_caveats(case):
    result = api.get_waste_lens(1)
    assert result.label.tolist() == ["modelled estimate"]
    assert "conversion factors are unverified placeholders" in result.attrs["caveats"]
    assert result.supply_stress_risk.between(0, 100).all()


def test_no_lever_changes(case, monkeypatch):
    for mock in (False, True):
        if mock:
            monkeypatch.setenv("WARDLUME_MOCK", "1")
        result = api.run_simulation(1, {})
        assert isinstance(result, api.SimulationResult)
        assert result.baseline == result.scenario
        assert result.delta == dict.fromkeys(result.baseline, 0)
        assert result.bed_days_freed == 0
        assert set(result.resource_ranges) == {"energy_kwh", "water_m3", "waste_kg"}
        assert all(bounds == (0, 0) for bounds in result.resource_ranges.values())
        assert {"association, not causation", "synthetic data", "modelled estimate",
                "conversion factors are unverified placeholders"} <= set(result.caveats)


def test_processed_tables_are_preferred(case, tmp_path, monkeypatch):
    config = loader.assumptions()
    annual, quarter = loader.raw_tables(config)
    processed = tmp_path / "processed"
    processed.mkdir()
    annual.to_csv(processed / "country_year.csv", index=False)
    quarter.drop(columns="year").to_csv(processed / "country_quarter.csv", index=False)
    api.get_scorecard().to_csv(processed / "country_scorecard.csv", index=False)
    monkeypatch.setattr(loader, "DATA", tmp_path)
    observed, timeline = loader.tables(config)
    pd.testing.assert_frame_equal(annual, observed)
    pd.testing.assert_series_equal(quarter.year, timeline.year)
    assert len(api.get_scorecard()) == 32


def test_scenario_shorter_stay_frees_bed_days(case):
    result = api.run_simulation(1, {"los_days_delta": -0.5})
    assert result.bed_days_freed > 0
    assert result.delta["bed_days_used"] == -result.bed_days_freed
    assert any("Coefficient-bound sensitivity" in item for item in result.caveats)
