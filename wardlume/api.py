"""Public interface used by the Streamlit app."""

import math
import os
from dataclasses import dataclass

import pandas as pd

from . import models
from . import _loader as loader
from .models import LEVER_KEYS


@dataclass
class SimulationResult:
    country_id: int
    levers: dict
    baseline: dict
    scenario: dict
    delta: dict
    bed_days_freed: float
    resource_ranges: dict
    caveats: list[str]


def _backend():
    if os.getenv("WARDLUME_MOCK") == "1":
        from . import mock

        return mock
    return models


def get_scorecard(income_group: str | None = None) -> pd.DataFrame:
    return _backend().get_scorecard(income_group)


def get_drivers() -> pd.DataFrame:
    return _backend().get_drivers()


def run_stress_test(
    shock_scale: float = 1.0,
    strain_threshold: float | None = None,
    country_ids: list[int] | None = None,
) -> pd.DataFrame:
    return _backend().run_stress_test(shock_scale, strain_threshold, country_ids)


def get_waste_lens(country_id: int | None = None) -> pd.DataFrame:
    return _backend().get_waste_lens(country_id)


def run_simulation(country_id: int, levers: dict) -> SimulationResult:
    defaults = dict.fromkeys(LEVER_KEYS, 0)
    unknown_keys = levers.keys() - defaults.keys()
    if unknown_keys:
        raise ValueError(f"Unknown levers: {', '.join(sorted(unknown_keys))}")
    values = defaults | levers
    if not all(math.isfinite(value) for value in values.values()):
        raise ValueError("Simulation levers must be finite.")
    if values["spend_pct"] <= -100:
        raise ValueError("spend_pct must leave positive spending.")
    bounds = loader.assumptions()["simulation_lever_bounds"]

    for key, value in values.items():
        lower = bounds[key]["min"]
        upper = bounds[key]["max"]

        if not lower <= value <= upper:
            raise ValueError(
                f"{key} must be between {lower} and {upper}."
            )

    return _backend().run_simulation(country_id, values)


def get_backtest() -> pd.DataFrame:
    """Return the held-out forecast comparison."""
    return _backend().get_backtest()
