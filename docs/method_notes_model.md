# WardLume modeller notes

All performance, staffing and spending results describe the **synthetic hackathon case**. They cannot be used as evidence about real countries. Numerical checks below were run against the supplied CSVs via the raw fallback.

## Input and peer groups

The loader uses the Data Lead's processed annual and quarterly tables when both exist. A supplied country scorecard overrides recomputation. Otherwise each region contributes its share of the country's regional population to each country-quarter mean. Annual performance is the mean of the four quarters. The annual workforce survey is weighted separately and repeated by survey year for quarterly display. Respiratory data can be supplemented from the raw files if missing from the processed quarter table. Bed-day calculations use national reference population from country.csv in thousands, or the processed population field if supplied without that raw file.

The case has 32 countries, 212 regional systems, 5,936 regional performance rows and 224 country-years. At regional grain, the acute-minus-baseline wait shock varies by 2.99 weeks across country means and by 0.89 weeks around those means within countries (standard deviations, unweighted for this diagnostic). The 2024 same-quarter-as-2023 regional wait MAE is 1.49 weeks, above the suggested 1.2. The country-year persistence forecast is a different benchmark. The forecast fits annual data and makes no claim about seasonal structure. Average beds per 1,000 are 4.58 in the high-income group and 0.65 in the low-income group.

## Recovery and stress

- Reference: 2018 Q1–2020 Q1. Acute: 2020 Q2–2021 Q3. Latest scorecard: 2024. Country mean baseline and acute ICU occupancy are 71.03% and 81.21%. The UK wait increases 94.16%; Germany decreases 2.32%, slightly beyond the suggested −2% edge.
- Raw fallback strain equally weights ICU occupancy, the share of ED visits missing the four-hour target, and positive relative wait deterioration capped at 100. Workforce pressure averages vacancy percentage and burnout index. Processed inputs use the Data Lead's indices.
- Recovered allows a wait increase up to 5% and an ED gap no worse than −3 points; improvement counts as meeting the requirement. Partial allows up to 25% wait increase if the recovered rule is missed. At these cut-offs 0 recover, 11 are partial and 21 have not recovered. Median wait deterioration is 30.37%; median ED gap is −9.32 points. This explains why the current bands are strict in this case. Review whether to keep them as service goals before presenting rankings. Ranks sort within income group by status, then strain, then country ID.
- The stress test scales adverse differences between each country's baseline and acute extrema: maximum ICU and waits, minimum ED target attainment. These may come from different quarters. At scale 1, peak ICU has a median of 86.0% and an interquartile range of 80.50–88.83%; an illustrative threshold of 85% flags 18 of 32 countries. This is a scenario threshold, with no claim of a clinical standard.
- For recovery, shift each observed post-acute gap by the difference between the scaled and historical adverse peak. Count quarters from 2021 Q4 to the first quarter within the ICU baseline, the wait allowance, and the ED allowance for the adverse metrics. If the replay never reaches those bounds, extend its last observation using each fitted post-acute linear slope. A returned 40 means the cap was reached and may indicate no recovery within the horizon. Zero shock returns baseline ICU and waits, zero recovery time and no incremental breach. The threshold check uses strict exceedance.

## Drivers and held-out forecast

Two OLS panels estimate within-country associations for wait and ED target attainment. Both include year and country effects, naturally absorbing time-invariant income differences, and use country-clustered standard errors with t intervals. Each 2024 cross-section check uses one predictor plus income-group effects and HC3 standard errors; it estimates a pooled within-income association. Term strings carry method, outcome and predictor so the response columns can stay fixed. A 95% interval crossing zero is reported as no clear link. The unadjusted significance threshold is exploratory across several predictors.

No wait predictor in the panel has an interval excluding zero. The significant ED links are higher nurse density (+2.23 points per nurse per 1,000 people, p=.016), longer stays (−4.13 points per day, p=.012) and higher bed density (+6.12 points per bed per 1,000 people, p=.033). Bed density flips direction in the cross-section (−0.52 points, p=.040). Higher log spending is linked to shorter waits in the cross-section (−2.92 weeks per log unit, p=.034) but its panel interval includes zero.

The forecast anchors results to the last known wait. It projects the final training-year change in predictors through the train-only wait coefficients. The baselines hold the final wait constant or extend its last observed annual change. All forecasts are fixed-origin and use no test-period covariates or future year effects.

| Training and holdout | Last observed MAE / RMSE | Naive trend MAE / RMSE | Panel MAE / RMSE |
|---|---:|---:|---:|
| Through 2022 → 2023–2024 | 2.574 / 3.039 | 2.150 / 3.193 | 1.693 / 2.096 |
| Through 2023 → 2024 | 1.236 / 1.476 | 0.895 / 1.075 | 0.902 / 1.128 |

Units are weeks. The panel beats persistence in both splits but loses to the naive trend in the one-year holdout. The API's `beats_naive` flag compares MAE against persistence.

## Waste and scenario estimates

**Modelled estimate.** Estimated annual bed-days used equal beds per 1,000 × population in thousands × 365 × ICU occupancy fraction. ICU occupancy is a rough proxy for all-bed occupancy. LOS bed-day exposure is the positive gap from the within-income 25th percentile divided by the country's current average stay, multiplied by estimated bed-days used. Readmission exposure is the positive percentage-point gap from the corresponding peer benchmark, divided by 100 and multiplied by the same bed-days. The two peer-benchmark exposures may overlap. The lower combined opportunity is the larger individual exposure, capped at estimated occupied bed-days. The upper opportunity is their sum, also capped at estimated occupied bed-days. Environmental ranges apply the lower conversion factor to the lower opportunity and the upper factor to the upper opportunity. These are illustrative bounds, not confidence intervals or clinically validated avoidable bed-days.

Supply risk is a weighted mean of within-income percentile ranks for acute peak ICU and respiratory rises over baseline and lower 2024 spending. The demand normalisation proxy compares mean 2023–2024 ICU occupancy with acute peak occupancy. It measures the relative decline, floored at zero. It does not measure actual procurement losses. It is a scenario proxy. The case records no purchases, stock, water, energy or clinical waste.

The simulator changes the wait prediction using staffing density, log spending and LOS changes with the fitted wait coefficients. The wait change shifts the wait component of strain while other components stay fixed. Readmission has no fitted wait coefficient and changes bed-days only. Apply signed LOS and readmission adjustments with the same denominators as above. Scenario occupied bed-days are bounded between zero and estimated annual bed capacity. Excess modelled demand is disclosed when capacity is exceeded. The simulator enforces configured lever limits and an illustrative minimum LOS floor. LOS and readmission adjustments may overlap. Report sensitivity to the individual coefficient endpoints for wait and strain in the caveats. These bounds ignore covariance and do not constitute a joint confidence interval or a prediction interval.

All three conversion factors are **unverified placeholders**. Available facility averages do not establish marginal resource savings from one fewer occupied bed-day. Source applicable marginal energy, water and clinical waste factors before using or highlighting those ranges. The Waste Lens exposes this caveat in DataFrame `attrs["caveats"]` so the column contract stays fixed. The simulation exposes it in `caveats`.

## Running locally

Install requirements, put the five supplied CSVs in `data/raw/`, then run `python -m pytest -q` from the repository root. The supplied synthetic CSVs are included in the repository following organiser permission as confirmed by the project team. Set `WARDLUME_MOCK=1` to exercise the interface without the case files. The mock fixtures serve interface development.


## Official challenge evidence

The Challenge Evidence module provides sixteen
descriptive evidence tables covering pandemic shock,
elective backlog, healthcare spending, workforce
strain and disease trends.

International comparisons use equal-country means
after regional population-weighted aggregation.
The EU comparison represents the ten sampled EU
countries rather than the entire European Union.

Elective waiting-time change bands are illustrative
descriptive groups, not statistically fitted clusters.

Vacancy and burnout correlations use 1,484 repeated
regional survey observations. Pooled correlations
do not establish causal effects.

WHO regional comparisons represent sampled countries.
Recorded cancer incidence is not age-standardised
and may reflect differences in diagnosis and reporting.

All findings describe the synthetic challenge case.
