"""Scientific invariants for WardLume resource models."""

import pytest

from wardlume import models


CONFIG = {
    "conversion_factors": {
        "energy_kwh": {"low": 1.0, "high": 3.0},
        "water_m3": {"low": 0.05, "high": 0.2},
        "waste_kg": {"low": 0.1, "high": 0.5},
    }
}


def test_overlap_resource_bounds():
    result = models._overlap_resource_ranges(
        100, 20, 1000, CONFIG
    )

    assert result["energy_kwh"] == pytest.approx((100, 360))
    assert result["water_m3"] == pytest.approx((5, 24))
    assert result["waste_kg"] == pytest.approx((10, 60))


def test_zero_opportunity():
    result = models._overlap_resource_ranges(
        0, 0, 1000, CONFIG
    )

    assert all(
        bounds == (0, 0)
        for bounds in result.values()
    )


def test_combined_capacity_cap():
    result = models._overlap_resource_ranges(
        80, 70, 100, CONFIG
    )

    assert result["energy_kwh"] == pytest.approx((80, 300))


def test_single_opportunity():
    result = models._overlap_resource_ranges(
        100, 0, 1000, CONFIG
    )

    assert result["energy_kwh"] == pytest.approx((100, 300))


def test_overlap_symmetry():
    first = models._overlap_resource_ranges(
        100, 20, 1000, CONFIG
    )

    second = models._overlap_resource_ranges(
        20, 100, 1000, CONFIG
    )

    assert first == second


@pytest.mark.parametrize(
    "used,fraction,capacity,expected",
    [
        (850, 0.25, 1000, (1000, 62.5)),
        (850, 0, 1000, (850, 0)),
        (850, -0.5, 1000, (425, 0)),
        (850, -2, 1000, (0, 0)),
        (1000, 0.2, 1000, (1000, 200)),
    ],
)
def test_simulator_capacity_bounds(
    used, fraction, capacity, expected
):
    result = models._bounded_bed_days(
        used, fraction, capacity
    )

    assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "lever,value",
    [
        ("nurses_pct", -21),
        ("nurses_pct", 31),
        ("doctors_pct", -21),
        ("doctors_pct", 31),
        ("los_days_delta", -2.1),
        ("los_days_delta", 2.1),
        ("readmission_pts_delta", -5.1),
        ("readmission_pts_delta", 5.1),
        ("spend_pct", -21),
        ("spend_pct", 31),
    ],
)
def test_simulator_rejects_out_of_range_levers(
    lever, value, monkeypatch
):
    from wardlume import api

    monkeypatch.setenv("WARDLUME_MOCK", "1")

    with pytest.raises(ValueError, match=lever):
        api.run_simulation(1, {lever: value})


@pytest.mark.parametrize(
    "lever,value",
    [
        ("nurses_pct", -20),
        ("nurses_pct", 30),
        ("doctors_pct", -20),
        ("doctors_pct", 30),
        ("los_days_delta", -2),
        ("los_days_delta", 2),
        ("readmission_pts_delta", -5),
        ("readmission_pts_delta", 5),
        ("spend_pct", -20),
        ("spend_pct", 30),
    ],
)
def test_simulator_accepts_boundary_values(
    lever, value, monkeypatch
):
    from wardlume import api

    monkeypatch.setenv("WARDLUME_MOCK", "1")

    result = api.run_simulation(
        1, {lever: value}
    )

    assert isinstance(result, api.SimulationResult)
    assert result.levers[lever] == value


@pytest.mark.parametrize(
    "used,fraction,capacity,expected",
    [
        (850, 0.25, 1000, (1000, 62.5)),
        (850, 0, 1000, (850, 0)),
        (850, -0.5, 1000, (425, 0)),
        (850, -2, 1000, (0, 0)),
        (1000, 0.2, 1000, (1000, 200)),
    ],
)
def test_simulator_capacity_bounds(
    used, fraction, capacity, expected
):
    result = models._bounded_bed_days(
        used, fraction, capacity
    )

    assert result == pytest.approx(expected)


@pytest.mark.parametrize(
    "lever,value",
    [
        ("nurses_pct", -21),
        ("nurses_pct", 31),
        ("doctors_pct", -21),
        ("doctors_pct", 31),
        ("los_days_delta", -2.1),
        ("los_days_delta", 2.1),
        ("readmission_pts_delta", -5.1),
        ("readmission_pts_delta", 5.1),
        ("spend_pct", -21),
        ("spend_pct", 31),
    ],
)
def test_simulator_rejects_out_of_range_levers(
    lever, value, monkeypatch
):
    from wardlume import api

    monkeypatch.setenv("WARDLUME_MOCK", "1")

    with pytest.raises(ValueError, match=lever):
        api.run_simulation(1, {lever: value})


@pytest.mark.parametrize(
    "lever,value",
    [
        ("nurses_pct", -20),
        ("nurses_pct", 30),
        ("doctors_pct", -20),
        ("doctors_pct", 30),
        ("los_days_delta", -2),
        ("los_days_delta", 2),
        ("readmission_pts_delta", -5),
        ("readmission_pts_delta", 5),
        ("spend_pct", -20),
        ("spend_pct", 30),
    ],
)
def test_simulator_accepts_boundary_values(
    lever, value, monkeypatch
):
    from wardlume import api

    monkeypatch.setenv("WARDLUME_MOCK", "1")

    result = api.run_simulation(
        1, {lever: value}
    )

    assert isinstance(result, api.SimulationResult)
    assert result.levers[lever] == value
