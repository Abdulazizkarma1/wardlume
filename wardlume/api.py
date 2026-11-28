"""Public interface used by the Streamlit app."""

import os
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import yaml

from . import models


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
    if strain_threshold is None:
        path = Path(__file__).resolve().parents[1] / "config" / "assumptions.yaml"
        with path.open(encoding="utf-8") as file:
            strain_threshold = yaml.safe_load(file)["icu_occupancy_threshold_pct"]["value"]
    return _backend().run_stress_test(shock_scale, strain_threshold, country_ids)


def get_waste_lens(country_id: int | None = None) -> pd.DataFrame:
    return _backend().get_waste_lens(country_id)


def run_simulation(country_id: int, levers: dict) -> SimulationResult:
    defaults = dict.fromkeys(
        ["nurses_pct", "doctors_pct", "los_days_delta", "readmission_pts_delta", "spend_pct"],
        0,
    )
    unknown_keys = levers.keys() - defaults.keys()
    if unknown_keys:
        raise ValueError(f"Unknown levers: {', '.join(sorted(unknown_keys))}")
    return _backend().run_simulation(country_id, defaults | levers)
