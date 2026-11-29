
"""WardLume healthcare intelligence homepage."""

import sys
from pathlib import Path

# Ensure the project package is importable on Streamlit Cloud.
ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st

from components.layout import (
    setup_page, footer, mobile_disclosure, NAVIGATION
)
from wardlume.api import get_scorecard


setup_page("Overview")

st.markdown(
    """
    <div class="wardlume-hero">
        <h1>WardLume</h1>
        <p>Healthcare Resilience & Sustainable Resource Intelligence</p>
        <p>Better Care. Less Waste. Greater Resilience.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

mobile_disclosure()

with st.container(key="wardlume_desktop_caption"):
    st.caption(
        "10Alytics Global Data Hackathon 2026 | "
        "Health Track | SDG 12"
    )

st.subheader("Project scope")

with st.container(key="wardlume_scope_grid"):
    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Countries", "32")
    c2.metric("Healthcare regions", "212")
    c3.metric("Years covered", "7")
    c4.metric("SDG focus", "12")

with st.container(key="wardlume_mobile_scope"):
    st.markdown(
        """
        <div class="wardlume-mobile-kpis">
            <div class="wardlume-mobile-kpi">
                <div class="wardlume-mobile-kpi-label">Countries</div>
                <div class="wardlume-mobile-kpi-value">32</div>
            </div>
            <div class="wardlume-mobile-kpi">
                <div class="wardlume-mobile-kpi-label">Regions</div>
                <div class="wardlume-mobile-kpi-value">212</div>
            </div>
            <div class="wardlume-mobile-kpi">
                <div class="wardlume-mobile-kpi-label">Years</div>
                <div class="wardlume-mobile-kpi-value">7</div>
            </div>
            <div class="wardlume-mobile-kpi">
                <div class="wardlume-mobile-kpi-label">SDG focus</div>
                <div class="wardlume-mobile-kpi-value">12</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

with st.container(key="wardlume_scope_caption"):
    st.caption(
        "Synthetic challenge dataset scope: 2018-2024. "
        "32 countries and 212 healthcare regions."
    )

st.subheader("Intelligence modules")

modules = [
    (
        "Resilience Scorecard",
        "Compare healthcare capacity, system strain "
        "and recovery performance.",
    ),
    (
        "Recovery Drivers",
        "Explore factors associated with "
        "healthcare system recovery.",
    ),
    (
        "Stress Test",
        "Explore healthcare resilience under "
        "hypothetical future shocks.",
    ),
    (
        "Waste & Supply Lens",
        "Assess resource efficiency, supply pressure "
        "and modelled environmental impacts.",
    ),
    (
        "Resource Simulator",
        "Explore potential operational interventions "
        "and resource savings.",
    ),
    (
        "Recommendations",
        "Translate analytical insights into "
        "prioritised decision-support recommendations.",
    ),
]

with st.container(key="wardlume_modules"):
    for start in range(0, len(modules), 3):
        columns = st.columns(3)

        for column, module in zip(
            columns, modules[start:start + 3]
        ):
            with column:
                with st.container(border=True):
                    st.subheader(module[0])
                    st.write(module[1])

with st.container(key="wardlume_mobile_modules"):
    for path, label in NAVIGATION[1:]:
        st.page_link(path, label=label)

st.subheader("Healthcare resilience preview")

try:
    scorecard = get_scorecard()

    if not scorecard.empty:
        st.subheader("Executive intelligence summary")

        total = scorecard["country_id"].nunique()

        recovered = int(
            scorecard["recovery_status"].eq("Recovered").sum()
        )

        partial = int(
            scorecard["recovery_status"].eq("Partial").sum()
        )

        highest = scorecard.loc[
            scorecard["strain_index_latest"].idxmax()
        ]

        average = scorecard["strain_index_latest"].mean()

        with st.container(key="wardlume_summary_grid"):
            e1, e2, e3, e4 = st.columns(4)

            e1.metric("Fully recovered", f"{recovered}/{total}")
            e2.metric("Partially recovered", f"{partial}/{total}")
            e3.metric("Mean strain index", f"{average:.1f}/100")
            e4.metric(
                "Highest strain",
                str(highest["country_name"])
            )

        st.info(
            "Headline recommendation: prioritise systems with "
            "persistent strain for targeted capacity and resource "
            "efficiency assessment, while protecting clinical safety."
        )

        st.caption(
            "Findings are calculated from the active synthetic "
            "dataset. Recovery classifications depend on "
            "WardLume's illustrative modelling thresholds."
        )

        st.subheader("Country-level evidence")

        st.dataframe(
            scorecard,
            hide_index=True,
            width="stretch",
        )
    else:
        st.info("Scorecard data is not yet available.")

except (NotImplementedError, FileNotFoundError):
    st.info("The analytical backend is under development.")

import os

if os.getenv("WARDLUME_MOCK") == "1":
    st.warning(
        "Synthetic demonstration data. "
        "Displayed results are not actual healthcare findings."
    )

st.subheader("Our mission")

st.write(
    "WardLume helps healthcare decision-makers understand "
    "system performance, explore operational risks, "
    "identify potential resource inefficiencies and "
    "evaluate sustainable interventions."
)

footer()
