# WardLume

### Healthcare Resilience & Sustainable Resource Intelligence

**Better Care. Less Waste. Greater Resilience.**

---

## Global Data Hackathon 2026

- Competition: 10Alytics Global Data Hackathon
- Track: Healthcare
- Sustainability focus: UN SDG 12
- Dataset period: 2018–2024
- Countries: 32
- Regional healthcare systems: 212

## Overview

WardLume is an interactive healthcare intelligence platform
designed to explore health-system resilience, operational
recovery, workforce pressure and sustainable resource use.

It transforms the supplied synthetic challenge dataset into
descriptive evidence, statistical associations, scenario
simulations and decision-support recommendations.

WardLume goes beyond retrospective reporting by enabling
users to explore hypothetical future shocks and resource
management interventions.

## Core capabilities

| Module | Purpose |
|---|---|
| Home | Executive intelligence and key findings |
| Resilience Scorecard | Country recovery and peer benchmarking |
| Recovery Drivers | Statistical associations and forecast evaluation |
| Stress Test | Hypothetical healthcare shock simulation |
| Waste & Supply Lens | Resource opportunity and supply-risk proxies |
| Resource Simulator | Interactive intervention scenarios |
| Recommendations | Evidence-informed decision support |
| Challenge Evidence | Official challenge descriptive analytics |

## Key findings

The following findings describe the synthetic challenge
dataset, not observed national healthcare outcomes.

- All 32 sampled countries experienced increased mean
  ICU occupancy during the acute pandemic phase.
- Mean ICU occupancy increased from approximately
  71.03% to 81.21%.
- Nine countries experienced elective waiting-time
  increases exceeding 100% between 2019 and 2021.
- The annual mean burnout index peaked in 2022 at 72.22.
- Regional vacancy and burnout observations showed
  a positive Pearson correlation of approximately 0.58.
- Under the illustrative historical-scale shock scenario,
  18 of 32 countries exceeded an ICU threshold of 85%.

## Technology stack

- Python
- Streamlit
- pandas and NumPy
- SciPy
- statsmodels
- scikit-learn
- Altair
- pytest

## Repository structure

```text
wardlume/
├── app/
│   ├── Home.py
│   ├── components/
│   └── pages/
├── config/
│   └── assumptions.yaml
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── tests/
├── wardlume/
│   ├── api.py
│   ├── evidence.py
│   ├── models.py
│   ├── mock.py
│   └── _loader.py
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Abdulazizkarma1/wardlume.git
cd wardlume
```

Create and activate a Python virtual environment.

The locally validated runtime is Python 3.14.5.

```bash
python -m venv .venv
```

Windows Git Bash:

```bash
source .venv/Scripts/activate
```

Linux or macOS:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
python -m streamlit run app/Home.py
```

Open:

http://localhost:8501

The supplied synthetic challenge CSV files are included
under data/raw with organiser permission as confirmed
by the project team.

## Demonstration mode

To explore the interface without the challenge data:

```bash
WARDLUME_MOCK=1 python -m streamlit run app/Home.py
```

The Challenge Evidence module requires the supplied
challenge dataset.

## Quality assurance

At the locally validated release checkpoint:

- 93 automated regression tests passed.
- 32 manual functional acceptance checks passed.
- All eight dashboard modules were locally validated.
- Sixteen challenge evidence tables were tested.
- Dataset integrity fingerprints were generated.

Run automated tests:

```bash
python -m pytest -q
```

## Scientific methodology

WardLume uses:

- Population-weighted regional aggregation
- Country and income-group benchmarking
- Fixed-effects panel regression
- Country-clustered standard errors
- Held-out forecast evaluation
- Hypothetical shock simulation
- Overlap-aware resource opportunity estimates
- Capacity-constrained intervention modelling

See:

- [Data schema](SCHEMA.md)
- [Model methodology](docs/method_notes_model.md)
- [Modelling assumptions](config/assumptions.yaml)

## Scientific limitations

The healthcare performance, workforce and spending
observations are synthetic challenge data.

WardLume is a research and competition demonstration,
not a clinically validated decision system.

- Statistical associations do not establish causation.
- ICU occupancy is used as an imperfect proxy for
  general hospital bed occupancy.
- Peer benchmarks do not establish clinically avoidable
  hospital stays or readmissions.
- Resource conversion factors remain unverified
  illustrative assumptions.
- Demand normalisation is not measured procurement loss.
- Scenario outputs do not represent guaranteed savings.
- Recovery thresholds are illustrative modelling rules.

## Sustainable Development Goal 12

WardLume explores analytical opportunities relevant to:

- SDG 12.2: Efficient use of natural resources
- SDG 12.5: Waste prevention and reduction
- SDG 12.7: Sustainable procurement practices

These are conceptual contributions, not measurements
of official SDG indicators.

## Deployment

Public application URL: pending deployment verification.

## Project team

Developed collaboratively for the 10Alytics Global
Data Hackathon 2026.

---

**WardLume — Better Care. Less Waste. Greater Resilience.**

## Engineering Portfolio

[View my engineering contributions and project architecture](PORTFOLIO.md)
