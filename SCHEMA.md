# WardLume data and model contract

Use snake_case, integer IDs, percentages in the 0–100 range for proportion fields, units in column names, and complete output tables without missing values. Signed changes can be negative. Proposed country aggregation is a regional population-weighted average per measure using population_thousands, pending Data Lead confirmation.

## Processed tables

| File | Grain |
|---|---|
| country_year.csv | 32 countries × 2018–2024, 224 rows |
| country_quarter.csv | Country and year_quarter, plus pandemic_phase |
| country_scorecard.csv | 32 countries, one row each |
| region_year.csv | System and year for outlier views |

Annual columns are `country_id, iso3, country_name, income_group, who_region, is_eu_member, year, icu_occupancy_pct, ed_4hr_pct, elective_wait_weeks, avg_length_of_stay_days, readmission_30d_pct, beds_per_1000, health_spend_per_capita_usd, doctors_per_1000, nurses_per_1000, vacancy_rate_pct, burnout_index, strain_index, workforce_pressure_index`. Both derived indices range from 0 to 100, higher is worse.

The quarterly table uses the same measures with `year_quarter` (YYYY-QN) and `pandemic_phase`. Repeat annual workforce values across quarters and use `doctors_per_1000_annual, nurses_per_1000_annual, vacancy_rate_pct_annual, burnout_index_annual, workforce_pressure_index_annual`. The region table adds integer `system_id` to identify the regional system.

## Application API

The app calls `wardlume.api`. Set `WARDLUME_MOCK=1` to use synthetic fixtures.

- `get_scorecard(income_group: str | None = None)` returns the scorecard CSV columns: `country_id, country_name, income_group, wait_change_pct, ed_gap_pts, icu_shock_pts, strain_index_latest, workforce_pressure_latest, recovery_status, rank_in_income_group`. Wait change is relative to the pre-pandemic average, ED gap is 2024 minus the pre-pandemic average, and ICU shock is acute-phase minus pre-pandemic. Latest indices use 2024. Status is Recovered, Partial, or Not recovered. Rank 1 is best within the income group.
- `get_drivers()` returns `term, coef, ci_low, ci_high, p_value, n_obs, interpretation_text`.
- `run_stress_test(shock_scale=1.0, strain_threshold=85.0, country_ids=None)` returns `country_id, country_name, peak_icu_pct, breaches_threshold, quarters_to_recover, peak_wait_weeks`. The threshold is an ICU occupancy percentage. The omitted threshold resolves from configuration.
- `get_waste_lens(country_id=None)` returns `country_id, avoidable_bed_days_los, avoidable_bed_days_readmit, supply_stress_risk, procurement_exposure_pct, energy_kwh_low, energy_kwh_high, water_m3_low, water_m3_high, waste_kg_low, waste_kg_high`. Supply stress is 0–100.
- `run_simulation(country_id, levers)` returns `SimulationResult`. The lever keys are `nurses_pct, doctors_pct, los_days_delta, readmission_pts_delta, spend_pct`; omitted levers resolve to zero. Baseline, scenario and delta each have `wait_weeks, strain_index, bed_days_used`. The result also includes `country_id, levers, bed_days_freed, resource_ranges, caveats`. Resource ranges map `energy_kwh, water_m3, waste_kg` to low/high tuples.

Baseline periods, thresholds and conversion factors live in `config/assumptions.yaml`, each with a source. Display “modelled estimate” whenever presenting waste or resource results.
