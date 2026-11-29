# WARDLUME

## Data Methodology and Analytical Findings

---

## 1. Project Background and Analytical Objectives

Healthcare systems face the challenge of expanding service capacity, maintaining quality of care and ensuring the availability of essential medical supplies while managing workforce constraints and limited financial and physical resources.

Inefficient resource planning can contribute to overcrowded services, delayed patient care, supply shortages, unnecessary procurement, expired medical supplies and avoidable healthcare waste. Addressing these challenges requires more than monitoring service performance; it requires understanding how capacity, workforce availability and resource utilisation interact.

WardLume is being developed as a data-driven healthcare resource planning solution. Its objective is to help healthcare providers identify operational pressures, assess potential risks, evaluate resource-related decisions and develop practical interventions that support more efficient healthcare delivery.

The initial analysis focuses on:

- Assessing healthcare performance and identifying indicators of capacity strain.
- Measuring workforce pressure and examining its relationship with service performance.
- Evaluating how healthcare systems responded to pandemic-related pressures and how their performance changed across different pandemic phases.
- Comparing elective care waiting times before, during and after the pandemic, including differences between countries and regions.
- Examining healthcare spending and workforce trends to understand wider operational pressures.
- Identifying long-term disease patterns across WHO regions and World Bank income groups.
- Evaluating changes in healthcare system performance between the pre-pandemic baseline and 2024.
- Establishing an analytical foundation for identifying resource allocation challenges.
- Supporting the development of supply, waste and resource-efficiency analysis.

The analysis is intended to provide an evidence base for healthcare capacity planning and resource-related decisions. It also establishes the limitations of the available data so that recommendations and any subsequent modelling remain appropriately qualified.

---

## 2. Data Sources and Scope

The analysis uses five datasets supplied for the 10Alytics Global Hackathon.

| Dataset | Records | Variables | Description |
|---|---|---|---|
| Country | 32 | 9 | Country reference attributes |
| Date | 28 | 9 | Quarterly date and pandemic-period information |
| Health System | 212 | 7 | Health system identifiers and characteristics |
| Health Performance | 5,936 | 17 | Quarterly healthcare performance indicators |
| Workforce | 1,484 | 10 | Annual workforce indicators |

The datasets cover 32 countries, 212 fictional health systems and 28 quarters between 2018 and 2024.

The country dataset provides reference attributes including WHO region, World Bank income group, OECD and EU membership, and country population. The health system dataset contains system-level characteristics, including population and hospital counts.

The health performance dataset contains quarterly indicators relating to healthcare capacity, service performance, patient outcomes, disease prevalence and healthcare spending.

The workforce dataset contains annual indicators relating to doctors, nurses, staff vacancies, burnout and international recruitment. Workforce observations are recorded in the fourth quarter of each year.

Country reference attributes are based on real-world information. Healthcare performance, workforce and spending records are simulated for the hackathon scenario. Consequently, findings describe the supplied analytical scenario and should not be interpreted as actual measured national healthcare outcomes.

---

## 3. Data Quality Assessment and Preparation

Python and Pandas were used for data inspection, validation and preparation.

The following checks were performed:

| Validation area | Result |
|---|---|
| Missing values | None identified |
| Duplicate full records | None identified |
| Primary and composite key duplicates | None identified |
| Unmatched foreign-key relationships | None identified |
| Health system-country consistency | No mismatches identified |
| Percentage and index range checks | No invalid values identified in the checks performed |
| Workforce year coverage | 212 records per year, 2018–2024 |
| Workforce observation period | All records correspond to Q4 |

Descriptive statistics and value-range checks were also conducted to examine distributions and identify unusual observations. Unusual values were not automatically classified as errors without supporting evidence.

The analysis retained the original source datasets and created working copies for preparation and integration. The five original source files remain preserved in `data/raw/`, while derived analytical outputs are stored in `data/processed/`.

The preparation process also included checking date coverage, workforce observation frequency, system-country relationships and the consistency of records before and after integration.

---

## 4. Data Integration and Analytical Structure

The datasets were integrated using shared identifiers, including `country_id`, `system_id` and `date_id`.

Left joins were used to retain the relevant performance and workforce records while adding corresponding health system, country and date attributes.

Three principal analytical structures were developed:

| Analytical structure | Dimensions | Purpose |
|---|---|---|
| Quarterly analysis | 5,936 rows × 42 columns | Healthcare performance and system context |
| Annual analysis | 1,484 rows × 28 columns | Workforce indicators and system context |
| WardLume integrated analysis | 5,936 rows × 45 columns | Combined healthcare performance and workforce indicators |

Additional analytical structures were derived to support annual performance comparisons, pandemic-phase analysis, health system recovery, country-level comparisons and workforce and disease trend analysis.

These included:

- Annual performance averages by health system and year.
- Pandemic-phase performance summaries.
- Health system recovery results.
- Country-level recovery summaries.
- Country-level elective waiting-time comparisons.
- Quarterly elective waiting-time trends for Nordic countries and Germany.
- UK and EU comparisons of elective waiting times and healthcare spending.
- Annual workforce trend summaries.
- Disease trend summaries by WHO region and income group.

Post-integration validation confirmed that expected records were retained, required joined fields were populated and duplicate system-period records were not introduced.

**Workforce alignment:** Annual workforce observations were joined to quarterly performance using `system_id` and year. Each annual observation therefore appears alongside the four corresponding quarterly records. These repeated values remain annual measurements and are not independent quarterly observations.

For analyses requiring annual healthcare performance, quarterly records were aggregated by health system and year using arithmetic means. This allowed annual performance to be compared with annual workforce observations without treating the workforce data as quarterly measurements.

---

## 5. Indicator Development and Index Construction

Two composite indices were developed to assess healthcare system strain and workforce pressure.

### 5.1 Healthcare Strain Index

The Healthcare Strain Index combines three indicators:

| Indicator | Relationship with strain | Treatment |
|---|---|---|
| ICU occupancy | Higher occupancy indicates greater strain | Min-max normalisation |
| ED 4-hour performance | Lower performance indicates greater strain | Reverse normalisation |
| Elective waiting time | Longer waits indicate greater strain | Min-max normalisation |

Min-max normalisation converts each indicator to a 0–100 scale.

For indicators where higher values indicate greater strain:

`Score = ((x - minimum) / (maximum - minimum)) × 100`

For ED 4-hour performance, where lower values indicate greater strain:

`Score = ((maximum - x) / (maximum - minimum)) × 100`

The composite index uses equal weighting:

`Strain Index = (ICU Strain Score + ED Strain Score + Waiting Strain Score) / 3`

Higher scores indicate greater relative healthcare system strain.

### 5.2 Workforce Pressure Index

The Workforce Pressure Index combines:

- Staff vacancy rate.
- Workforce burnout index.

Both indicators were normalised to a 0–100 scale using min-max normalisation.

The composite index is:

`Workforce Pressure Index = (Vacancy Pressure Score + Burnout Pressure Score) / 2`

Higher scores indicate greater relative workforce pressure.

**Index assumptions:** Equal weighting was applied to the selected indicators. Min-max scaling was based on the observed dataset ranges. These indices are relative analytical measures, not externally validated clinical or workforce classifications.

---

## 6. Pandemic-Phase and Healthcare Capacity Analysis

Healthcare performance was examined across the four pandemic phases defined in the supplied date dataset:

| Pandemic phase | Period |
|---|---|
| Pre-Pandemic | 2018 Q1–2020 Q1 |
| Acute Pandemic | 2020 Q2–2021 Q3 |
| Recovery | 2021 Q4–2022 Q4 |
| Post-Pandemic | 2023 Q1–2024 Q4 |

Quarterly performance records were grouped by health system and pandemic phase. Average values were then calculated for selected indicators to examine changes in healthcare performance across the periods.

The analysis considered:

- Beds per 1,000 population.
- ICU occupancy.
- ED 4-hour performance.
- Elective waiting times.
- Excess mortality.
- Mortality.
- Average length of stay.
- 30-day readmission.
- Healthcare spending per capita.

Each phase contained observations from all 212 health systems.

The phase-level results showed that average ICU occupancy increased from 72.31% in the pre-pandemic phase to 81.81% during the acute pandemic phase. It subsequently declined to 72.15% in the post-pandemic period.

ED 4-hour performance declined from 81.09% before the pandemic to 65.09% during the recovery phase. It improved to 70.28% in the post-pandemic phase but remained below the pre-pandemic average.

Average elective waiting times increased from 9.15 weeks before the pandemic to 15.16 weeks during the acute phase and 15.03 weeks during recovery. They declined to 12.24 weeks in the post-pandemic phase but remained above the pre-pandemic level.

Excess mortality also increased substantially during the pandemic phases, reaching an average of 22.50 per 100,000 during the acute phase, compared with 0.08 before the pandemic.

These results indicate that the pressures experienced by health systems were not limited to critical care capacity. Elective care access and emergency department performance also experienced substantial disruption.

**Capacity analysis:** Beds per 1,000 population declined from an average of 3.83 before the pandemic to 3.76 during the acute phase and 3.65 in the post-pandemic phase. Average length of stay and readmission rates remained relatively stable across the four phases. These measures provide additional context for interpreting capacity and service utilisation, but do not independently establish avoidable resource use.

---

## 7. Elective Care Backlog and Recovery Analysis

Elective waiting times were examined at health system and country levels to understand how access to non-emergency care changed during and after the pandemic.

### 7.1 Country-level comparison: 2019 and 2021

A comparison was conducted between average elective waiting times in 2019 and 2021 for each health system. The results were then aggregated by country.

The comparison included:

- 2019 average elective waiting time.
- 2021 average elective waiting time.
- Absolute change in waiting weeks.
- Percentage change relative to 2019.

All 32 countries recorded an increase in average elective waiting times between 2019 and 2021.

Examples included:

| Country | 2019 average | 2021 average | Increase |
|---|---|---|---|
| France | 9.8 weeks | 31.4 weeks | 21.6 weeks |
| Netherlands | — | — | 13.7 weeks |
| Germany | — | — | 13.5 weeks |
| South Africa | — | — | 13.4 weeks |
| United Kingdom | 7.8 weeks | 13.8 weeks | 6.0 weeks |
| New Zealand | — | — | 1.2 weeks |

Country averages were calculated across their respective health systems. The results are descriptive comparisons within the simulated dataset.

### 7.2 Nordic countries and Germany: post-2021 quarterly trends

A separate quarterly analysis examined elective waiting-time trends in Denmark, Finland, Norway, Sweden and Germany.

The analysis covered 2022 Q1 to 2024 Q4 and calculated average waiting times by country, year and quarter.

The purpose was to examine whether waiting times continued to improve, stabilised or increased during the post-2021 period rather than relying only on a single annual comparison.

Each country was represented by eight health systems in the analysis.

The resulting quarterly trend visualisation provides a more detailed view of differences in the pace and pattern of elective care recovery across the selected countries.

### 7.3 United Kingdom versus European Union

Elective waiting times were also compared between the United Kingdom and EU health systems.

Annual averages were calculated using the health systems included in each group. The EU comparison contained 80 health systems across 10 countries, while the UK group contained 12 health systems from one country.

The results showed:

| Year | EU average waiting time | UK average waiting time |
|---|---|---|
| 2019 | 8.92 weeks | 7.80 weeks |
| 2021 | 19.20 weeks | 13.85 weeks |
| 2024 | 11.49 weeks | 15.49 weeks |

The EU group experienced a sharper increase during the pandemic period and subsequently recorded a decline by 2024. The UK group recorded a later peak in 2023 and remained above the EU average in 2024.

These comparisons are arithmetic averages across health systems, not population-weighted or patient-level estimates.

---

## 8. Healthcare Spending Analysis: United Kingdom versus European Union

Annual healthcare spending per capita was examined to compare spending trends between UK and EU health systems.

The `health_spend_per_capita_usd` indicator was aggregated by year and group. The analysis used arithmetic averages across the health systems represented in each group.

The results showed that average spending per capita was higher in the EU group than in the UK group throughout the 2018–2024 period.

| Year | EU average (USD) | UK average (USD) |
|---|---|---|
| 2018 | 4,974.77 | 4,295.27 |
| 2019 | 5,157.01 | 4,437.00 |
| 2020 | 5,335.77 | 4,605.12 |
| 2021 | 5,519.39 | 4,773.21 |
| 2022 | 5,728.57 | 4,924.96 |
| 2023 | 5,917.72 | 5,126.15 |
| 2024 | 6,126.40 | 5,306.67 |

The indicator represents annualised healthcare spending per capita in US dollars. It is not a quarterly expenditure total or a direct measure of procurement efficiency.

The comparison provides financial context for interpreting differences in healthcare performance. Higher spending does not, on its own, demonstrate better service delivery, greater efficiency or improved patient outcomes.

---

## 9. Healthcare Workforce Pressure Analysis

Workforce indicators were examined to understand changes in staffing pressure and their relationship with healthcare operations.

The analysis considered:

- Burnout index.
- Staff vacancy rate.
- Doctors per 1,000 population.
- Nurses per 1,000 population.
- International recruitment percentage.
- Workforce Pressure Index.

### 9.1 Annual burnout and vacancy trends

Annual averages were calculated across the 212 health systems for each year from 2018 to 2024.

Average burnout increased from 58.06 in 2018 to a peak of 72.26 in 2022. It subsequently declined to 63.68 in 2024.

Average vacancy rate followed a similar pattern, increasing from 6.77% in 2018 to 11.07% in 2022 before declining to 7.99% in 2024.

Although both indicators improved after 2022, their 2024 averages remained above their 2018 levels.

### 9.2 Relationship between vacancy and burnout

Pearson correlation was used to examine the relationship between staff vacancy rates and burnout index across the annual workforce observations.

The analysis produced a correlation coefficient of approximately 0.58.

This indicates a moderate positive association between staff vacancy rates and burnout within the supplied dataset. Higher vacancy rates tended to occur alongside higher burnout scores.

The relationship does not establish that vacancies directly caused burnout or that burnout directly caused vacancies.

### 9.3 United Kingdom versus European Union workforce pressure

Annual burnout, vacancy and Workforce Pressure Index averages were compared between UK and EU health systems.

The comparison showed that:

- Burnout peaked in 2022 for both groups.
- UK burnout averages were higher than EU averages throughout the period.
- UK vacancy rates were also consistently higher.
- Both groups recorded improvements after 2022, although the UK group remained under greater workforce pressure in 2024.

The results suggest that workforce pressure remained an important consideration even as some healthcare performance indicators improved after the acute pandemic period.

---

## 10. Long-Term Disease Trends

Long-term disease trends were examined using the available quarterly health performance records.

The analysis focused on:

- Cardiovascular prevalence.
- Diabetes prevalence.
- Cancer incidence.
- Respiratory illness.

Records were aggregated annually and examined across WHO regions and World Bank income groups.

The purpose was to explore differences in the distribution and development of selected disease indicators across regional and economic classifications.

Heatmaps were generated to support comparisons of annual diabetes prevalence across WHO regions and income groups.

These visualisations provide an overview of the patterns represented in the simulated dataset. They should not be interpreted as evidence of actual disease prevalence or as proof that income group or WHO region causes differences in disease outcomes.

The interpretation of regional comparisons also considers the uneven representation of countries in the dataset. In particular, the WHO Eastern Mediterranean and South-East Asia regions each contain only one country, limiting the strength of regional generalisations.

---

## 11. Recovery Analysis

Recovery analysis assessed changes in healthcare performance between the official pre-pandemic baseline and the final observation year.

- **Baseline:** Average performance across the nine pre-pandemic quarters, from 2018 Q1 to 2020 Q1 inclusive.
- **Comparison year:** 2024, using the annual average of the four quarterly observations for each health system.

The baseline was calculated directly from quarterly performance records classified as Pre-Pandemic in the supplied date dataset. Each of the 212 health systems contributed nine quarterly observations to the baseline calculation, giving 1,908 observations in total.

The 2024 comparison values were obtained from annual health system performance averages. This allowed the analysis to compare each health system's average performance during the official pre-pandemic period with its average performance in 2024.

The following indicators were assessed:

- ICU occupancy.
- ED 4-hour performance.
- Elective waiting time.
- Healthcare Strain Index.

For indicators where lower values represent improvement:

`Recovery (%) = ((Baseline - 2024 Value) / Baseline) × 100`

For ED 4-hour performance, where higher values represent improvement:

`Recovery (%) = ((2024 Value - Baseline) / Baseline) × 100`

Positive results indicate improvement, negative results indicate deterioration, and zero indicates no change.

Recovery was calculated for 212 health systems and subsequently aggregated into country-level summaries for 32 countries. Country summaries are arithmetic averages across the respective health systems and are not population-weighted.

### 11.1 Recovery findings

The recovery analysis produced the following average results across 212 health systems:

| Indicator | Average recovery |
|---|---|
| ICU occupancy | +0.72% |
| ED 4-hour performance | -12.03% |
| Elective waiting time | -27.93% |
| Healthcare Strain Index | -24.11% |

The findings indicate that:

- ICU occupancy showed a slight average improvement relative to the pre-pandemic baseline.
- ED 4-hour performance deteriorated by an average of 12.03%.
- Elective waiting times deteriorated by an average of 27.93%.
- The Healthcare Strain Index deteriorated by an average of 24.11%.

The comparison of ICU occupancy and the composite Strain Index further demonstrates that ICU occupancy alone does not adequately represent overall healthcare system strain.

Rwanda, for example, recorded a 3.31% improvement in ICU occupancy alongside a 32.03% deterioration in its Strain Index.

The findings reinforce the importance of examining multiple dimensions of healthcare performance when assessing system recovery.

These results describe relative changes between the defined baseline and 2024. They do not establish causal relationships or demonstrate that the pandemic was the sole cause of the observed differences.

**Aggregation and interpretation:** Recovery percentages
are calculated at health-system level and then averaged
without population weighting. The notebook's min-max
Healthcare Strain Index differs from the application's
operational Healthcare Strain Index. These results
should not be treated as interchangeable with the
application scorecard.

The operational application uses population-weighted
regional aggregation for country-level indicators.
Differences between notebook and application results
may therefore reflect aggregation methods, index
construction and recovery definitions rather than
calculation errors.

---

## 12. Assumptions, Limitations and Data Gaps

The current analysis is subject to the following limitations:

1. **Simulated data:** Healthcare performance, workforce and spending records are simulated and do not represent actual national healthcare outcomes.
2. **Index weighting:** Equal weighting was applied to the composite indices. Alternative weighting methods may produce different results.
3. **Relative normalisation:** Min-max scores depend on the observed dataset ranges. Future comparisons require consistent reference ranges or recalibration.
4. **Workforce frequency:** Workforce observations are annual Q4 measurements, limiting the assessment of within-year changes.
5. **Country aggregation:** Country-level comparisons are arithmetic averages and do not account for differences in health system population sizes.
6. **Uneven regional representation:** Some WHO regions have limited country representation, which restricts the generalisability of regional comparisons.
7. **Supply and inventory data:** The supplied datasets do not directly measure stockouts, overstocking, expired medicines, inventory balances or procurement inefficiencies.
8. **Healthcare waste and utilities:** Direct measurements of clinical waste, electricity consumption, water usage and carbon emissions are unavailable.
9. **Length of stay:** Average length of stay alone cannot establish total or avoidable patient bed-days without additional admissions, discharge or patient-day information.
10. **Environmental impact:** Operational improvements cannot automatically be interpreted as actual reductions in resource consumption or environmental impact. Such estimates require additional evidence and documented assumptions.
11. **Correlation and causality:** Statistical associations identified in the analysis do not establish causal relationships.
12. **Spending interpretation:** Per-capita healthcare spending does not directly measure the efficiency of procurement or the effectiveness of resource allocation.
13. **Disease indicators:** Disease trends are descriptive patterns within the simulated dataset and should not be interpreted as actual epidemiological estimates.

---

## 13. Supply, Procurement, Waste and Environmental Analysis: Data Considerations

The supplied datasets provide useful indicators of healthcare capacity, service performance and workforce pressure. However, they do not directly contain the inventory, procurement, waste or utility measurements needed to quantify actual supply shortages or environmental resource consumption.

For this reason, the supply and resource-efficiency dimension of WardLume requires a distinction between observed indicators, analytical proxies and illustrative scenario assumptions.

Potential supporting indicators include:

- ICU occupancy and respiratory illness trends as indicators of potential operational and supply pressure.
- Average length of stay and readmission rates as contextual indicators for resource utilisation.
- Healthcare spending per capita as a broad financial context measure.
- Changes in service demand and capacity as inputs for procurement planning scenarios.

These indicators may help identify areas requiring further investigation, but they do not independently establish the existence of stockouts, excess inventory, expired medicines or avoidable waste.

Where the application uses estimated bed-days, peer comparisons, illustrative utility conversion factors or simulated intervention scenarios, these should be presented as modelled estimates or planning scenarios rather than measured outcomes.

Any environmental estimates based on assumed energy, water or clinical waste consumption per bed-day must clearly disclose their conversion factors and limitations.

External datasets may provide additional context on medicine availability, healthcare facility electricity access or facility-level supply management. However, external country-level or facility-level observations must not be joined to the fictional health systems as though they directly describe those systems.

The objective is to support practical resource-planning decisions while avoiding unsupported claims about actual procurement savings, inventory shortages or environmental reductions.

---

## 14. Analytical Outputs and Further Investigation

The analysis generated several derived datasets to support the different analytical stages.

The principal integrated outputs include:

| Output file | Purpose |
|---|---|
| `quarterly_analysis.csv` | Quarterly healthcare performance analysis |
| `annual_analysis.csv` | Annual workforce analysis |
| `wardlume_analysis.csv` | Integrated performance and workforce dataset |
| `annual_performance.csv` | Annual health system performance averages |
| `recovery_analysis.csv` | Health system recovery results |
| `country_recovery_summary.csv` | Country-level recovery summaries |
| `phase_analysis.csv` | Health system pandemic-phase analysis |
| `phase_summary.csv` | Aggregate pandemic-phase summaries |
| `capacity_summary.csv` | Healthcare capacity summaries |
| `waiting_2019_2021.csv` | Health system waiting-time comparisons |
| `country_waiting_comparison.csv` | Country waiting-time comparisons |
| `nordic_germany_quarterly.csv` | Nordic and German quarterly trends |
| `uk_eu_waiting.csv` | UK and EU waiting-time comparisons |
| `uk_eu_spending.csv` | UK and EU spending comparisons |
| `uk_eu_waiting_weighted.csv` | Weighted waiting-time comparisons |
| `annual_burnout.csv` | Annual workforce burnout trends |
| `uk_eu_workforce.csv` | UK and EU workforce comparisons |
| `disease_annual.csv` | Annual disease trend analysis |

Additional derived outputs support pandemic-phase comparisons, country-level elective waiting-time analysis, Nordic and Germany quarterly trends, UK-EU comparisons, workforce analysis and disease trend visualisations.

The five original source datasets remain in `data/raw/`. Derived analytical files and summaries are maintained in `data/processed/`.

The final repository should contain the corresponding analytical outputs generated by the Python workflow. The exact list of exported files should be checked against the final contents of `data/processed/` before submission.

---

## 14.1 Analytical Reproducibility Validation

The official analytical notebook from source commit
`21a2aa1` was executed independently in an isolated
Python 3.14.5 environment.

Validation results:

- All 70 notebook cells executed successfully.
- Zero execution errors.
- All 23 generated CSV datasets contained no missing values.
- Five original source datasets passed SHA-256 verification.
- Baseline coverage comprised 1,908 observations across
  212 health systems and nine pre-pandemic quarters.
- All 212 regional recovery records were numerically
  equivalent to the independently reconciled results.
- All 32 country recovery records matched exactly.
- All 1,484 annual performance records were numerically
  equivalent within the specified floating-point tolerance.

The maximum absolute numerical difference across the
three compared datasets was approximately 4.26e-14.

These checks establish computational reproducibility
and consistency for the compared datasets. They do not
constitute clinical validation, external certification
or evidence of real-world healthcare outcomes.

---

## 15. Conclusion

The completed core analysis establishes WardLume's analytical foundation through data validation, integration, healthcare strain measurement, workforce pressure assessment, pandemic-phase comparisons, elective care analysis, healthcare spending comparisons, disease trend exploration and recovery analysis.

The findings show that healthcare system recovery cannot be assessed through a single performance indicator. Although ICU occupancy returned close to its pre-pandemic average, emergency department performance and elective waiting times remained under pressure in the 2024 comparison.

Workforce analysis also showed that burnout and staff vacancies increased during the pandemic period and remained above their 2018 averages in 2024.

Together, these findings provide a broader basis for examining healthcare capacity, service performance and workforce resilience.

The next stage of WardLume's development extends this foundation towards medical supply efficiency, healthcare waste and resource consumption. These areas require careful use of additional evidence, transparent assumptions and clearly labelled scenario estimates.

The overall objective is to develop a practical healthcare resource-planning solution that helps providers identify operational pressures, assess potential resource risks and make more informed decisions while maintaining service capacity and quality of care.
