"""Official challenge descriptive evidence dashboard."""

import os

import pandas as pd
import streamlit as st

from components.layout import setup_page, page_header, footer
from wardlume.evidence import build_evidence


setup_page("Challenge Evidence")

page_header(
    "Challenge Evidence",
    "Five analytical areas addressing the official "
    "healthcare sustainability challenge.",
)

st.caption(
    "2018-2024 | Synthetic challenge dataset | "
    "Descriptive analysis, not observed national outcomes."
)

if os.getenv("WARDLUME_MOCK") == "1":
    st.info(
        "Synthetic demonstration mode. "
        "Challenge-specific evidence requires the "
        "supplied challenge dataset."
    )
    footer()
    st.stop()


@st.cache_data(show_spinner=False, ttl=300)
def load_evidence():
    return build_evidence()


try:
    with st.spinner("Loading challenge evidence..."):
        evidence = load_evidence()

except FileNotFoundError:
    st.warning(
        "Challenge dataset unavailable. "
        "Install the required challenge CSV files "
        "in data/raw and reload this page."
    )
    footer()
    st.stop()


def evidence_table(key, title):
    frame = evidence[key]

    with st.expander(title):
        st.dataframe(
            frame.round(3),
            width="stretch",
            hide_index=True,
        )

        export = frame.assign(
            data_provenance="Synthetic challenge dataset"
        )

        st.download_button(
            "Download CSV",
            data=export.to_csv(index=False),
            file_name=f"wardlume_{key}.csv",
            mime="text/csv",
            key=f"download_{key}",
        )


def line_chart(key, index, columns):
    frame = evidence[key].set_index(index)

    st.line_chart(
        frame[columns],
        width="stretch",
    )


def grouped_line(key, index, group, metric):
    frame = evidence[key].pivot(
        index=index,
        columns=group,
        values=metric,
    )

    st.line_chart(
        frame,
        width="stretch",
    )


icu = evidence["icu_shock"]
workforce = evidence["vacancy_burnout"]

c1, c2, c3, c4 = st.columns(4)

c1.metric("Countries", len(icu))
c2.metric("Analytical areas", 5)
c3.metric("Evidence tables", len(evidence))
c4.metric("Workforce records", f"{len(workforce):,}")

st.divider()

tabs = st.tabs([
    "Pandemic Shock",
    "Elective Backlog",
    "Health Spending",
    "Workforce Strain",
    "Disease Trends",
])


# AREA 1
with tabs[0]:

    st.subheader("Pandemic shock and healthcare capacity")

    baseline = icu["baseline_icu_pct"].mean()
    acute = icu["acute_icu_pct"].mean()

    a, b, c = st.columns(3)

    a.metric("Baseline ICU", f"{baseline:.2f}%")
    b.metric("Acute ICU", f"{acute:.2f}%")
    c.metric("ICU increase", f"{acute-baseline:+.2f} pp")

    st.caption(
        "Baseline: 2018 Q1-2020 Q1. "
        "Acute phase: 2020 Q2-2021 Q3. "
        "Equal-country means."
    )

    st.bar_chart(
        icu.set_index("country_name")[
            ["baseline_icu_pct", "acute_icu_pct"]
        ],
        width="stretch",
    )

    highest = icu.loc[icu["change_pp"].idxmax()]

    st.info(
        f"{highest['country_name']} recorded the "
        f"largest ICU increase: "
        f"{highest['change_pp']:.2f} percentage points."
    )

    evidence_table("icu_shock", "ICU comparison data")

    st.subheader("Emergency department performance")

    ed = evidence["ed_quarterly"]
    worst = ed.loc[ed["ed_4hr_pct"].idxmin()]

    a, b = st.columns(2)

    a.metric("Worst quarter", worst["year_quarter"])
    b.metric("Four-hour performance",
             f"{worst['ed_4hr_pct']:.2f}%")

    line_chart(
        "ed_quarterly",
        "year_quarter",
        ["ed_4hr_pct"],
    )

    evidence_table("ed_quarterly", "Quarterly ED data")

    st.subheader("Respiratory illness and recovery")

    respiratory = evidence["respiratory_quarterly"]

    peak = respiratory.loc[
        respiratory["respiratory_illness_pct"].idxmax()
    ]

    recovered = respiratory.loc[
        respiratory["year_quarter"].gt("2021Q3")
        & respiratory["difference_pp"].le(0)
    ]

    a, b, c = st.columns(3)

    a.metric("Baseline",
             f"{respiratory['baseline_pct'].iloc[0]:.2f}%")

    b.metric("Peak",
             f"{peak['respiratory_illness_pct']:.2f}%")

    c.metric(
        "First post-acute baseline crossing",
        recovered.iloc[0]["year_quarter"]
        if not recovered.empty else "Not reached",
    )

    line_chart(
        "respiratory_quarterly",
        "year_quarter",
        ["respiratory_illness_pct", "baseline_pct"],
    )

    st.caption(
        "Baseline crossing describes the sample mean, "
        "not recovery of every country or healthcare service."
    )

    evidence_table(
        "respiratory_quarterly",
        "Respiratory illness data",
    )


# AREA 2
with tabs[1]:

    st.subheader("Elective treatment backlog")

    backlog = evidence["elective_backlog"]

    wait_2019 = backlog["wait_2019_weeks"].mean()
    wait_2021 = backlog["wait_2021_weeks"].mean()

    increase = (
        (wait_2021 / wait_2019 - 1) * 100
    )

    a, b, c = st.columns(3)

    a.metric("2019 mean wait", f"{wait_2019:.2f} weeks")
    b.metric("2021 mean wait", f"{wait_2021:.2f} weeks")
    c.metric("Mean wait increase", f"{increase:.1f}%")

    st.caption(
        "Percentage change in the equal-country mean, "
        "not the mean of individual percentage changes."
    )

    st.bar_chart(
        backlog.set_index("country_name")[
            ["wait_2019_weeks", "wait_2021_weeks"]
        ],
        width="stretch",
    )

    evidence_table(
        "elective_backlog",
        "Country waiting-time comparisons",
    )

    st.subheader("Countries with similar changes")

    groups = evidence["elective_change_groups"]

    st.bar_chart(
        groups.assign(
            change_group=groups["change_group"].astype(str)
        ).set_index("change_group")["countries"],
        width="stretch",
    )

    grouped = backlog.copy()

    grouped["change_band"] = pd.cut(
        grouped["change_pct"],
        bins=[
            -float("inf"), 0, 25, 50, 75,
            100, float("inf"),
        ],
        labels=[
            "No increase", "0-25%", "25-50%",
            "50-75%", "75-100%", "Above 100%",
        ],
    )

    st.dataframe(
        grouped[
            ["country_name", "change_pct", "change_band"]
        ].round(2),
        width="stretch",
        hide_index=True,
    )

    st.caption(
        "Bands are illustrative descriptive groups, "
        "not statistically estimated clusters."
    )

    evidence_table(
        "elective_change_groups",
        "Waiting-time group counts",
    )

    st.subheader("European recovery after 2021")

    grouped_line(
        "europe_recovery",
        "year_quarter",
        "country_name",
        "elective_wait_weeks",
    )

    evidence_table(
        "europe_recovery",
        "European quarterly recovery data",
    )

    st.subheader("United Kingdom versus EU sample")

    line_chart(
        "uk_eu_wait",
        "year",
        [
            "United Kingdom",
            "EU sample mean",
            "UK 2019 baseline",
        ],
    )

    latest = evidence["uk_eu_wait"].iloc[-1]

    st.info(
        f"In {int(latest['year'])}, UK waiting times "
        f"were {latest['gap']:.2f} weeks longer "
        "than the sampled EU mean."
    )

    evidence_table(
        "uk_eu_wait",
        "UK and EU waiting-time data",
    )


# AREA 3
with tabs[2]:

    st.subheader("Healthcare spending per capita")

    spending = evidence["spending_period_average"]

    a, b = st.columns(2)

    for col, (_, row) in zip(
        [a, b], spending.iterrows()
    ):
        col.metric(
            row["group"],
            f"${row['usd_per_person']:,.2f}",
        )

    st.caption(
        "Mean annual spending per person in USD, "
        "2018-2024. Not adjusted for inflation or PPP."
    )

    line_chart(
        "uk_eu_spending",
        "year",
        ["United Kingdom", "EU sample mean"],
    )

    st.caption(
        "Spending differences do not establish "
        "causal effects on recovery performance."
    )

    evidence_table(
        "uk_eu_spending",
        "Annual healthcare spending data",
    )

    evidence_table(
        "spending_period_average",
        "Full-period spending comparison",
    )


# AREA 4
with tabs[3]:

    st.subheader("Workforce strain and burnout")

    burnout = evidence["burnout_annual"]

    peak = burnout.loc[
        burnout["burnout_index"].idxmax()
    ]

    a, b = st.columns(2)

    a.metric("Peak burnout year", int(peak["year"]))
    b.metric("Peak burnout index",
             f"{peak['burnout_index']:.2f}/100")

    line_chart(
        "burnout_annual",
        "year",
        ["burnout_index"],
    )

    evidence_table(
        "burnout_annual",
        "Annual burnout data",
    )

    st.subheader("Vacancy and burnout relationship")

    pearson = workforce["vacancy_rate_pct"].corr(
        workforce["burnout_index"]
    )

    spearman = workforce["vacancy_rate_pct"].corr(
        workforce["burnout_index"],
        method="spearman",
    )

    a, b, c = st.columns(3)

    a.metric("Pearson correlation", f"{pearson:.3f}")
    b.metric("Spearman correlation", f"{spearman:.3f}")
    c.metric("Regional observations", len(workforce))

    st.scatter_chart(
        workforce,
        x="vacancy_rate_pct",
        y="burnout_index",
        color="survey_year",
        width="stretch",
    )

    st.caption(
        "Pooled regional survey observations repeat "
        "over time. Association does not imply causation."
    )

    evidence_table(
        "vacancy_burnout",
        "Regional workforce observations",
    )

    st.subheader("UK versus EU workforce vacancies")

    line_chart(
        "uk_eu_vacancy",
        "year",
        ["United Kingdom", "EU sample mean"],
    )

    evidence_table(
        "uk_eu_vacancy",
        "UK and EU vacancy data",
    )

    st.subheader("UK versus high-income peer burnout")

    line_chart(
        "uk_peer_burnout",
        "year",
        ["United Kingdom", "Other high-income countries"],
    )

    evidence_table(
        "uk_peer_burnout",
        "High-income peer burnout data",
    )


# AREA 5
with tabs[4]:

    st.subheader("Cardiovascular disease prevalence")

    grouped_line(
        "cardiovascular_trends",
        "year",
        "who_region",
        "cardiovascular_prevalence_pct",
    )

    evidence_table(
        "cardiovascular_trends",
        "Cardiovascular prevalence data",
    )

    st.subheader("Diabetes prevalence")

    grouped_line(
        "diabetes_trends",
        "year",
        "who_region",
        "diabetes_prevalence_pct",
    )

    evidence_table(
        "diabetes_trends",
        "Diabetes prevalence data",
    )

    st.caption(
        "Prevalence is expressed as a percentage. "
        "Regional averages represent sampled countries, "
        "not entire WHO regional populations. "
        "Two regions contain only one sampled country."
    )

    st.subheader("Recorded cancer incidence")

    grouped_line(
        "cancer_trends",
        "year",
        "income_group",
        "cancer_incidence_per_100k",
    )

    st.warning(
        "Recorded cancer incidence per 100,000 is "
        "not age-standardised here. Differences may "
        "reflect diagnostic access, reporting completeness "
        "and population age, not underlying disease burden alone."
    )

    evidence_table(
        "cancer_trends",
        "Recorded cancer incidence data",
    )


st.divider()

st.subheader("Methodology and interpretation")

st.markdown(
    """
- Regional observations are aggregated using the existing
  population-weighted country data loader.
- International comparisons give each included country
  equal weight.
- EU comparisons cover the ten EU countries represented
  in the challenge dataset.
- Quarterly observations are averaged for annual
  performance comparisons.
- Workforce surveys are annual observations.
- Correlations and descriptive trends do not establish
  causal relationships.
- All healthcare performance findings are synthetic.
"""
)

st.info(
    "Board recommendation: combine capacity monitoring, "
    "elective backlog management, workforce resilience "
    "and clinically validated resource-efficiency "
    "interventions to improve preparedness and sustainability."
)

footer()
