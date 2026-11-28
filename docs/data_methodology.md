WARDLUME

Data Methodology and Analytical Findings

1. Project Background and Analytical Objectives

Healthcare systems face the challenge of expanding service capacity, maintaining quality of care and ensuring the availability of essential medical supplies while managing workforce constraints and limited financial and physical resources.

Inefficient resource planning can contribute to overcrowded services, delayed patient care, supply shortages, unnecessary procurement, expired medical supplies and avoidable healthcare waste. Addressing these challenges requires more than monitoring service performance; it requires understanding how capacity, workforce availability and resource utilisation interact.

WardLume is being developed as a data-driven healthcare resource planning solution. Its objective is to help healthcare providers identify operational pressures, assess potential risks, evaluate resource-related decisions and develop practical interventions that support more efficient healthcare delivery.

The initial analysis focuses on:

 -  Assessing healthcare performance and identifying indicators of capacity strain.
 -  Measuring workforce pressure and examining its relationship with service performance.
 -  Evaluating changes in healthcare system performance between the pre-pandemic baseline and 2024.
 -  Establishing an analytical foundation for identifying resource allocation challenges.
 -  Supporting the subsequent development of supply, waste and resource-efficiency analysis.

2. Data Sources and Scope

The analysis uses five datasets supplied for the 10Alytics Global Hackathon.

|Dataset           |Records|Variables|Description                                   |
|------------------|------:|--------:|----------------------------------------------|
|Country           |32     |9        |Country reference attributes                  |
|Date              |28     |9        |Quarterly date and pandemic-period information|
|Health System     |212    |7        |Health system identifiers and characteristics |
|Health Performance|5,936  |17       |Quarterly healthcare performance indicators   |
|Workforce         |1,484  |10       |Annual workforce indicators                   |

The datasets cover 32 countries, 212 fictional health systems and 28 quarters between 2018 and 2024.

Country reference attributes are based on real-world information. Healthcare performance, workforce and spending records are simulated for the hackathon scenario. Consequently, findings describe the supplied analytical scenario and should not be interpreted as actual measured national healthcare outcomes.

3. Data Quality Assessment and Preparation

Python and Pandas were used for data inspection, validation and preparation.

The following checks were performed:

|Validation area                     |Result                                              |
|------------------------------------|----------------------------------------------------|
|Missing values                      |None identified                                     |
|Duplicate full records              |None identified                                     |
|Primary and composite key duplicates|None identified                                     |
|Unmatched foreign-key relationships |None identified                                     |
|Health system-country consistency   |No mismatches identified                            |
|Percentage and index range checks   |No invalid values identified in the checks performed|
|Workforce year coverage             |212 records per year, 2018–2024                     |
|Workforce observation period        |All records correspond to Q4                        |

Descriptive statistics and value-range checks were also conducted to examine distributions and identify unusual observations. Unusual values were not automatically classified as errors without supporting evidence.

Working copies were created for analysis. The five original source files remain preserved in data/raw/, while derived analytical outputs are stored in data/processed/.

4. Data Integration and Analytical Structure

The datasets were integrated using shared identifiers, including country_id, system_id and date_id.

Left joins were used to retain the relevant performance and workforce records while adding corresponding health system, country and date attributes.

Three principal analytical structures were developed:

|Analytical structure        |Dimensions             |Purpose                                                 |
|----------------------------|-----------------------|--------------------------------------------------------|
|Quarterly analysis          |5,936 rows × 38 columns|Healthcare performance and system context               |
|Annual analysis             |1,484 rows × 25 columns|Workforce indicators and system context                 |
|WardLume integrated analysis|5,936 rows × 45 columns|Combined healthcare performance and workforce indicators|

Additional annual performance, health system recovery and country-level summary datasets were derived from these structures.

Post-integration validation confirmed that expected records were retained, required joined fields were populated and duplicate system-period records were not introduced.

Workforce alignment: Annual workforce observations were joined to quarterly performance using system_id and year. Each annual observation therefore appears alongside the four corresponding quarterly records. These repeated values remain annual measurements and are not independent quarterly observations.

5. Indicator Development and Index Construction

Two composite indices were developed to assess healthcare system strain and workforce pressure.

5.1 Healthcare Strain Index

The Healthcare Strain Index combines three indicators:

|Indicator            |Relationship with strain                  |Treatment            |
|---------------------|------------------------------------------|---------------------|
|ICU occupancy        |Higher occupancy indicates greater strain |Min-max normalisation|
|ED 4-hour performance|Lower performance indicates greater strain|Reverse normalisation|
|Elective waiting time|Longer waits indicate greater strain      |Min-max normalisation|

Min-max normalisation converts each indicator to a 0–100 scale.

For indicators where higher values indicate greater strain:

Score = ((x - minimum) / (maximum - minimum)) × 100

For ED 4-hour performance, where lower values indicate greater strain:

Score = ((maximum - x) / (maximum - minimum)) × 100

The composite index uses equal weighting:

Strain Index = (ICU Strain Score + ED Strain Score + Waiting Strain Score) / 3

Higher scores indicate greater relative healthcare system strain.

5.2 Workforce Pressure Index

The Workforce Pressure Index combines:

 -  Staff vacancy rate.
 -  Workforce burnout index.

Both indicators were normalised to a 0–100 scale using min-max normalisation.

The composite index is:

Workforce Pressure Index = (Vacancy Pressure Score + Burnout Pressure Score) / 2

Higher scores indicate greater relative workforce pressure.

Index assumptions: Equal weighting was applied to the selected indicators. Min-max scaling was based on the observed dataset ranges. These indices are relative analytical measures, not externally validated clinical or workforce classifications.

6. Recovery Analysis

Recovery analysis assessed changes in healthcare performance between the pre-pandemic baseline and the final observation year.

 -  Baseline: Average performance across 2018 and 2019.
 -  Comparison year: 2024.

Quarterly performance indicators were aggregated into annual averages at health system level before comparison.

The following indicators were assessed:

 -  ICU occupancy.
 -  ED 4-hour performance.
 -  Elective waiting time.
 -  Healthcare Strain Index.

For indicators where lower values represent improvement:

Recovery (%) = ((Baseline - 2024 Value) / Baseline) × 100

For ED 4-hour performance, where higher values represent improvement:

Recovery (%) = ((2024 Value - Baseline) / Baseline) × 100

Positive results indicate improvement, negative results indicate deterioration, and zero indicates no change.

Recovery was calculated for 212 health systems and subsequently aggregated into country-level summaries for 32 countries. Country summaries are arithmetic averages across the respective health systems and are not population-weighted.

7. Key Findings and Analytical Implications

The recovery analysis produced the following average results across 212 health systems:

|Indicator              |Average recovery|
|-----------------------|---------------:|
|ICU occupancy          |+0.24%          |
|ED 4-hour performance  |-12.12%         |
|Elective waiting time  |-29.94%         |
|Healthcare Strain Index|-25.79%         |

The findings indicate that:

 -  ICU occupancy was broadly stable relative to baseline.
 -  ED 4-hour performance deteriorated by an average of 12.12%.
 -  Elective waiting times deteriorated by an average of 29.94%.
 -  Overall healthcare strain deteriorated by an average of 25.79%.
 -  All 212 health systems recorded negative Strain Index recovery.

The comparison of ICU occupancy and the composite Strain Index further demonstrated that ICU occupancy alone does not adequately represent overall healthcare system strain. Rwanda, for example, recorded a 2.66% improvement in ICU occupancy alongside a 34.37% deterioration in its Strain Index.

Analytical implication: Healthcare capacity should be assessed using multiple service-performance indicators rather than a single measure. Combining healthcare performance and workforce pressure provides a broader basis for identifying operational challenges and informing resource-related decisions.

These results describe changes and associations within the supplied dataset; they do not establish causal relationships.

8. Assumptions, Limitations and Data Gaps

The current analysis is subject to the following limitations:

 1. Simulated data: Healthcare performance, workforce and spending records are simulated and do not represent actual national healthcare outcomes.
 2. Index weighting: Equal weighting was applied to the composite indices. Alternative weighting methods may produce different results.
 3. Relative normalisation: Min-max scores depend on the observed dataset ranges. Future comparisons require consistent reference ranges or recalibration.
 4. Workforce frequency: Workforce observations are annual Q4 measurements, limiting the assessment of within-year changes.
 5. Country aggregation: Country-level recovery results are arithmetic averages and do not account for differences in health system population sizes.
 6. Supply and inventory data: The supplied datasets do not directly measure stockouts, overstocking, expired medicines, inventory balances or procurement inefficiencies.
 7. Healthcare waste and utilities: Direct measurements of clinical waste, electricity consumption, water usage and carbon emissions are unavailable.
 8. Length of stay: Average length of stay alone cannot establish total or avoidable patient bed-days without additional admissions, discharge or patient-day information.
 9. Environmental impact: Operational improvements cannot automatically be interpreted as actual reductions in resource consumption or environmental impact. Such estimates require additional evidence and documented assumptions.

9. Analytical Outputs and Further Investigation

Six derived analytical outputs were saved in data/processed/:

|Output file                   |Purpose                                     |
|------------------------------|--------------------------------------------|
|`quarterly_analysis.csv`      |Quarterly healthcare performance analysis   |
|`annual_analysis.csv`         |Annual workforce analysis                   |
|`wardlume_analysis.csv`       |Integrated performance and workforce dataset|
|`annual_performance.csv`      |Annual health system performance averages   |
|`recovery_analysis.csv`       |Health system recovery results              |
|`country_recovery_summary.csv`|Country-level recovery summaries            |
The five original source datasets remain in data/raw/.

Further Analytical Development: Waste and Supply Lens

The next phase will extend the current analysis to address the resource-efficiency dimension of the healthcare challenge.

Supplementary data investigation will focus on:

 - Medical inventory and essential supply availability.
 - Stockouts, overstocking and expired medical supplies.
 - Healthcare and clinical waste generation.
 - Hospital electricity and water consumption.
 - Potential relationships between resource utilisation, service capacity and operational efficiency.

Candidate datasets will be assessed for source reliability, coverage, measurement definitions, time periods and compatibility with the existing analytical structure.

External country-level evidence will be distinguished from the simulated health system records and will not be presented as direct measurements of individual fictional health systems.

The objective is to identify defensible indicators and develop practical recommendations or scenario-based estimates that can support healthcare providers in reducing avoidable resource use while maintaining service capacity and quality of care.

Any proxies or modelled estimates will be explicitly identified, with their assumptions and limitations documented.

Conclusion

The completed core analysis establishes WardLume’s initial analytical foundation through data validation, integration, healthcare strain measurement, workforce pressure assessment and recovery analysis.

The resulting analytical outputs provide a basis for further modelling, application development and resource-planning insights.

The next phase will extend this foundation to medical supply efficiency, healthcare waste and resource consumption, with the aim of developing measurable, practical and scalable recommendations for healthcare providers.