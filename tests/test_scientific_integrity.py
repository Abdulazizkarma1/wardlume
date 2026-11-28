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
