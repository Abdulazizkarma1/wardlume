
"""WardLume evidence-informed recommendations module."""

import os

import pandas as pd
import streamlit as st

from components.layout import setup_page, page_header, footer
from wardlume.api import get_scorecard, get_waste_lens


MOCK_MODE = os.getenv("WARDLUME_MOCK") == "1"

setup_page("Recommendations")

page_header(
    "Evidence-Based Recommendations",
    "Translate healthcare intelligence into prioritised "
    "decision-support recommendations.",
)


# ============================================================
# INTRODUCTION
# ============================================================

st.subheader("From intelligence to action")

st.write(
    "WardLume combines healthcare resilience and sustainable "
    "resource indicators to identify potential priorities "
    "for healthcare decision-makers."
)

st.info(
    "Recommendations are generated using transparent analytical "
    "rules. They are screening suggestions, not clinical advice, "
    "causal findings or validated policy prescriptions."
)


# ============================================================
# DATA LOADING
# ============================================================

try:
    scorecard = get_scorecard().copy()
    waste = get_waste_lens().copy()

except Exception as exc:
    st.error("Unable to load the analytical backend.")
    st.caption(str(exc))
    footer()
    st.stop()


required_scorecard = {
    "country_id",
    "country_name",
    "income_group",
    "wait_change_pct",
    "ed_gap_pts",
    "icu_shock_pts",
    "strain_index_latest",
    "workforce_pressure_latest",
    "recovery_status",
}

required_waste = {
    "country_id",
    "avoidable_bed_days_los",
    "avoidable_bed_days_readmit",
    "supply_stress_risk",
    "procurement_exposure_pct",
}

if not required_scorecard.issubset(scorecard.columns):
    st.error("Scorecard data does not satisfy the application contract.")
    footer()
    st.stop()

if not required_waste.issubset(waste.columns):
    st.error("Resource data does not satisfy the application contract.")
    footer()
    st.stop()

if scorecard.empty:
    st.warning("No healthcare systems are available.")
    footer()
    st.stop()


# ============================================================
# COUNTRY SELECTION
# ============================================================

st.subheader("Select healthcare system")

income_groups = sorted(
    scorecard["income_group"].dropna().unique().tolist()
)

selected_group = st.selectbox(
    "Income group",
    ["All income groups"] + income_groups,
)

filtered = scorecard.copy()

if selected_group != "All income groups":
    filtered = filtered.loc[
        filtered["income_group"].eq(selected_group)
    ]

filtered = filtered.sort_values("country_name")

if filtered.empty:
    st.warning("No healthcare systems match the selection.")
    footer()
    st.stop()

country_options = filtered["country_id"].tolist()

country_names = (
    filtered.set_index("country_id")["country_name"].to_dict()
)

country_id = st.selectbox(
    "Healthcare system",
    country_options,
    format_func=lambda value: country_names[value],
)

country = filtered.loc[
    filtered["country_id"].eq(country_id)
].iloc[0]

country_name = str(country["country_name"])

resource_rows = waste.loc[
    waste["country_id"].eq(country_id)
]

resource = (
    resource_rows.iloc[0]
    if not resource_rows.empty
    else None
)


# ============================================================
# EXECUTIVE ASSESSMENT
# ============================================================

st.subheader("Executive healthcare assessment")

with st.container(border=True):

    st.markdown(f"### {country_name}")

    st.caption(
        f"Income group: {country['income_group']}"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Recovery status",
        str(country["recovery_status"]),
    )

    c2.metric(
        "Healthcare strain",
        f"{country['strain_index_latest']:.1f}/100",
    )

    c3.metric(
        "Workforce pressure",
        f"{country['workforce_pressure_latest']:.1f}/100",
    )

    c4.metric(
        "Supply stress",
        (
            f"{resource['supply_stress_risk']:.1f}/100"
            if resource is not None
            else "Unavailable"
        ),
    )

    st.caption(
        "Higher index values indicate greater modelled pressure. "
        "Supply stress is a modelled estimate."
    )


# ============================================================
# RECOMMENDATION RULES
# ============================================================

# Illustrative screening thresholds.
# These are not validated clinical or policy thresholds.

HIGH_PRESSURE = 70.0
MODERATE_PRESSURE = 50.0
WAIT_INCREASE = 10.0
ED_DECLINE = -5.0
ICU_SHOCK = 15.0

recommendations = []


def add_recommendation(
    area,
    priority,
    evidence,
    action,
    expected_benefit,
    monitoring,
    sdg,
    owner,
    horizon,
):
    recommendations.append({
        "area": area,
        "priority": priority,
        "evidence": evidence,
        "action": action,
        "expected_benefit": expected_benefit,
        "monitoring": monitoring,
        "sdg": sdg,
        "owner": owner,
        "horizon": horizon,
    })


# ------------------------------------------------------------
# Healthcare system strain
# ------------------------------------------------------------

strain = float(country["strain_index_latest"])

if strain >= MODERATE_PRESSURE:

    add_recommendation(
        area="Healthcare capacity",
        priority=(
            "High"
            if strain >= HIGH_PRESSURE
            else "Medium"
        ),
        evidence=f"Latest strain index: {strain:.1f}/100.",
        action=(
            "Review capacity bottlenecks, patient flow, "
            "bed availability and demand management."
        ),
        expected_benefit=(
            "Potential improvement in capacity utilisation "
            "and operational resilience."
        ),
        monitoring="Strain index and waiting time",
        sdg="12.2",
        owner="Healthcare operations leadership",
        horizon="0–90 days",
    )


# ------------------------------------------------------------
# Workforce pressure
# ------------------------------------------------------------

workforce = float(country["workforce_pressure_latest"])

if workforce >= MODERATE_PRESSURE:

    add_recommendation(
        area="Workforce resilience",
        priority=(
            "High"
            if workforce >= HIGH_PRESSURE
            else "Medium"
        ),
        evidence=(
            f"Latest workforce pressure: {workforce:.1f}/100."
        ),
        action=(
            "Investigate staffing shortages, retention, "
            "workload distribution and workforce deployment. "
            "Evaluate staffing scenarios before implementation."
        ),
        expected_benefit=(
            "Potential reduction in workforce pressure "
            "and service delivery bottlenecks."
        ),
        monitoring="Workforce pressure and vacancy rates",
        sdg="12.2",
        owner="Workforce planning team",
        horizon="0–90 days",
    )


# ------------------------------------------------------------
# Waiting-time performance
# ------------------------------------------------------------

wait_change = float(country["wait_change_pct"])

if wait_change > 0:

    add_recommendation(
        area="Patient access",
        priority=(
            "High"
            if wait_change >= WAIT_INCREASE
            else "Medium"
        ),
        evidence=(
            f"Waiting time changed by {wait_change:+.1f}% "
            "relative to the pre-pandemic reference."
        ),
        action=(
            "Investigate elective care backlogs, scheduling "
            "efficiency, referral pathways and patient flow."
        ),
        expected_benefit=(
            "Potential improvement in timely access "
            "to healthcare services."
        ),
        monitoring="Elective waiting time",
        sdg="12.2",
        owner="Patient access and operations team",
        horizon="0–90 days",
    )


# ------------------------------------------------------------
# Emergency department performance
# ------------------------------------------------------------

ed_gap = float(country["ed_gap_pts"])

if ed_gap < 0:

    add_recommendation(
        area="Emergency care performance",
        priority=(
            "High"
            if ed_gap <= ED_DECLINE
            else "Medium"
        ),
        evidence=(
            f"Emergency department performance gap: "
            f"{ed_gap:+.1f} percentage points."
        ),
        action=(
            "Review emergency department flow, admission "
            "delays, discharge coordination and capacity constraints."
        ),
        expected_benefit=(
            "Potential improvement in emergency service flow."
        ),
        monitoring="Emergency department four-hour performance",
        sdg="12.2",
        owner="Emergency care leadership",
        horizon="0–90 days",
    )


# ------------------------------------------------------------
# Historical ICU shock
# ------------------------------------------------------------

icu_shock = float(country["icu_shock_pts"])

if icu_shock >= ICU_SHOCK:

    add_recommendation(
        area="Emergency preparedness",
        priority="Medium",
        evidence=(
            f"Historical ICU occupancy shock: "
            f"{icu_shock:.1f} percentage points."
        ),
        action=(
            "Review surge capacity, emergency preparedness "
            "and critical-care resource allocation. "
            "Evaluate alternative scenarios in the Stress Test."
        ),
        expected_benefit=(
            "Improved understanding of vulnerability "
            "to hypothetical demand shocks."
        ),
        monitoring="ICU occupancy and surge capacity",
        sdg="12.2",
        owner="Emergency preparedness team",
        horizon="30–180 days",
    )


# ------------------------------------------------------------
# Recovery status
# ------------------------------------------------------------

recovery_status = str(country["recovery_status"])

if recovery_status in {"Partial", "Not recovered"}:

    add_recommendation(
        area="Healthcare recovery",
        priority=(
            "High"
            if recovery_status == "Not recovered"
            else "Medium"
        ),
        evidence=f"Recovery classification: {recovery_status}.",
        action=(
            "Review persistent performance gaps and establish "
            "a monitored healthcare recovery programme."
        ),
        expected_benefit=(
            "More targeted recovery planning and accountability."
        ),
        monitoring="Recovery status and performance indicators",
        sdg="12.2",
        owner="Healthcare strategy leadership",
        horizon="0–180 days",
    )


# ============================================================
# SUSTAINABLE RESOURCE RECOMMENDATIONS
# ============================================================

if resource is not None:

    los_days = float(resource["avoidable_bed_days_los"])
    readmit_days = float(
        resource["avoidable_bed_days_readmit"]
    )
    supply_stress = float(resource["supply_stress_risk"])
    procurement = float(
        resource["procurement_exposure_pct"]
    )

    if los_days > 0:

        add_recommendation(
            area="Length-of-stay efficiency",
            priority="Medium",
            evidence=(
                f"{los_days:,.1f} peer-benchmark opportunity "
                "bed-days — modelled estimate."
            ),
            action=(
                "Investigate avoidable discharge delays, "
                "care coordination and clinically appropriate "
                "length-of-stay improvements."
            ),
            expected_benefit=(
                "Potential release of hospital capacity "
                "without compromising patient safety."
            ),
            monitoring="Length of stay and patient safety outcomes",
            sdg="12.2, 12.5",
            owner="Hospital operations and clinical governance",
            horizon="30–180 days",
        )

    if readmit_days > 0:

        add_recommendation(
            area="Readmission prevention",
            priority="Medium",
            evidence=(
                f"{readmit_days:,.1f} peer-benchmark opportunity "
                "readmission-related bed-days — modelled estimate."
            ),
            action=(
                "Review discharge planning, follow-up care "
                "and preventable readmission pathways."
            ),
            expected_benefit=(
                "Potential reduction in avoidable repeat "
                "hospital resource utilisation."
            ),
            monitoring="30-day readmission rate",
            sdg="12.2, 12.5",
            owner="Quality improvement team",
            horizon="30–180 days",
        )

    if supply_stress >= MODERATE_PRESSURE:

        add_recommendation(
            area="Essential supply resilience",
            priority=(
                "High"
                if supply_stress >= HIGH_PRESSURE
                else "Medium"
            ),
            evidence=(
                f"Supply stress index: {supply_stress:.1f}/100 "
                "— modelled estimate."
            ),
            action=(
                "Review inventory visibility, supplier reliability, "
                "stockout risks and essential supply forecasting."
            ),
            expected_benefit=(
                "Potential improvement in supply availability "
                "and inventory efficiency."
            ),
            monitoring="Stockouts, expiry rates and supply stress",
            sdg="12.2, 12.5, 12.7",
            owner="Supply chain and procurement team",
            horizon="0–90 days",
        )

    if procurement > 0:

        add_recommendation(
            area="Sustainable procurement",
            priority="Review",
            evidence=(
                f"Demand normalisation proxy: {procurement:.1f}% "
                "— modelled estimate, not measured loss."
            ),
            action=(
                "Investigate demand normalisation proxy, supplier "
                "performance, inventory expiry and sustainable "
                "purchasing opportunities."
            ),
            expected_benefit=(
                "Potential improvement in procurement "
                "accountability and resource efficiency."
            ),
            monitoring="Demand normalisation proxy and inventory waste",
            sdg="12.7",
            owner="Procurement leadership",
            horizon="90–365 days",
        )

else:

    st.warning(
        "Resource indicators are unavailable for this healthcare "
        "system. Resource-specific recommendations are omitted."
    )


# ============================================================
# DEFAULT MONITORING RECOMMENDATION
# ============================================================

if not recommendations:

    add_recommendation(
        area="Continuous monitoring",
        priority="Review",
        evidence=(
            "No available indicator triggered the "
            "current screening rules."
        ),
        action=(
            "Maintain routine monitoring and investigate "
            "local risks not captured by the available indicators."
        ),
        expected_benefit=(
            "Early identification of emerging operational risks."
        ),
        monitoring="Healthcare performance indicators",
        sdg="12.2",
        owner="Healthcare performance team",
        horizon="Ongoing",
    )


# ============================================================
# PRIORITISATION
# ============================================================

results = pd.DataFrame(recommendations)

priority_order = {
    "High": 0,
    "Medium": 1,
    "Review": 2,
}

results["priority_order"] = (
    results["priority"].map(priority_order)
)

results = (
    results.sort_values(
        ["priority_order", "area"]
    )
    .drop(columns="priority_order")
    .reset_index(drop=True)
)

results.insert(0, "country_name", country_name)

high_count = int(results["priority"].eq("High").sum())
medium_count = int(results["priority"].eq("Medium").sum())
review_count = int(results["priority"].eq("Review").sum())


# ============================================================
# PRIORITY SUMMARY
# ============================================================

st.subheader("Recommendation priority summary")

m1, m2, m3, m4 = st.columns(4)

m1.metric("Recommendations", len(results))
m2.metric("High priority", high_count)
m3.metric("Medium priority", medium_count)
m4.metric("Further review", review_count)

st.caption(
    "Priority classifications are based on illustrative "
    "screening rules, not validated risk predictions."
)

if high_count:

    st.warning(
        f"{high_count} area(s) meet the current "
        "high-priority screening criteria."
    )

else:

    st.info(
        "No available indicator triggered the current "
        "high-priority screening rules."
    )


# ============================================================
# PRIORITY MATRIX
# ============================================================

st.subheader("Decision-support priority matrix")

selected_priorities = st.multiselect(
    "Filter by priority",
    options=["High", "Medium", "Review"],
    default=["High", "Medium", "Review"],
)

visible = results.loc[
    results["priority"].isin(selected_priorities)
].copy()

if visible.empty:

    st.info("No recommendations match the selected priorities.")

else:

    st.dataframe(
        visible[
            ["area", "priority", "evidence", "horizon"]
        ].rename(columns={
            "area": "Focus area",
            "priority": "Priority",
            "evidence": "Supporting indicator",
            "horizon": "Suggested review horizon",
        }),
        hide_index=True,
        width="stretch",
    )


# ============================================================
# DETAILED RECOMMENDATIONS
# ============================================================

st.subheader("Recommended areas for action")

for _, recommendation in visible.iterrows():

    priority = recommendation["priority"]

    with st.expander(
        f"{priority.upper()} | {recommendation['area']}",
        expanded=priority == "High",
    ):

        st.markdown("**Supporting evidence**")
        st.write(recommendation["evidence"])

        st.markdown("**Suggested action**")
        st.write(recommendation["action"])

        st.markdown("**Potential benefit**")
        st.write(recommendation["expected_benefit"])

        c1, c2 = st.columns(2)

        with c1:

            st.markdown("**Monitoring indicator**")
            st.write(recommendation["monitoring"])

            st.markdown("**SDG 12 alignment**")
            st.write(recommendation["sdg"])

        with c2:

            st.markdown("**Suggested responsible team**")
            st.write(recommendation["owner"])

            st.markdown("**Suggested review horizon**")
            st.write(recommendation["horizon"])


# ============================================================
# IMPLEMENTATION ROADMAP
# ============================================================

st.subheader("Suggested implementation roadmap")

st.caption(
    "Illustrative implementation sequence. Actual timelines "
    "depend on local evidence, resources and governance."
)

r1, r2, r3 = st.columns(3)

with r1:

    with st.container(border=True):

        st.markdown("### 01 — Assess")
        st.markdown("**First 30 days**")

        st.write(
            "Validate indicators, investigate priority risks "
            "and engage relevant healthcare stakeholders."
        )

with r2:

    with st.container(border=True):

        st.markdown("### 02 — Evaluate")
        st.markdown("**30–90 days**")

        st.write(
            "Compare intervention options, assess feasibility "
            "and explore modelled scenarios."
        )

with r3:

    with st.container(border=True):

        st.markdown("### 03 — Monitor")
        st.markdown("**90–365 days**")

        st.write(
            "Where approved, implement suitable interventions "
            "and monitor performance, safety and resource outcomes."
        )


# ============================================================
# INTERVENTION EXPLORATION
# ============================================================

st.subheader("Explore intervention opportunities")

st.write(
    "Use WardLume's analytical modules to investigate "
    "recommendations before considering implementation."
)

a1, a2 = st.columns(2)

with a1:

    with st.container(border=True):

        st.markdown("### Healthcare Stress Test")

        st.write(
            "Evaluate vulnerability under hypothetical "
            "healthcare demand shocks."
        )

        st.page_link(
            "pages/03_Stress_Test.py",
            label="Open Stress Test",
            icon="📊",
        )

with a2:

    with st.container(border=True):

        st.markdown("### Resource Simulator")

        st.write(
            "Explore workforce, expenditure and operational "
            "intervention scenarios."
        )

        st.page_link(
            "pages/05_Resource_Simulator.py",
            label="Open Resource Simulator",
            icon="⚙️",
        )


# ============================================================
# SDG 12 ALIGNMENT
# ============================================================

st.subheader("Contribution to sustainable healthcare")

s1, s2, s3 = st.columns(3)

with s1:

    with st.container(border=True):

        st.markdown("### Resource efficiency")
        st.markdown("**SDG Target 12.2**")

        st.write(
            "Identify opportunities for more efficient "
            "healthcare resource utilisation."
        )

with s2:

    with st.container(border=True):

        st.markdown("### Waste prevention")
        st.markdown("**SDG Target 12.5**")

        st.write(
            "Investigate peer-benchmark opportunity resource "
            "consumption and waste generation."
        )

with s3:

    with st.container(border=True):

        st.markdown("### Sustainable procurement")
        st.markdown("**SDG Target 12.7**")

        st.write(
            "Support evidence-informed procurement "
            "and essential supply planning."
        )

st.caption(
    "These are conceptual contributions to SDG targets, "
    "not measurements of official SDG indicators."
)


# ============================================================
# EXPORT
# ============================================================

st.subheader("Export decision-support recommendations")

export_data = visible.copy()

export_data["data_mode"] = (
    "Synthetic demonstration"
    if MOCK_MODE
    else "Analytical backend"
)

export_data["disclaimer"] = (
    "Illustrative screening recommendations; "
    "requires local evidence and professional validation."
)

st.download_button(
    label="Download recommendations (CSV)",
    data=export_data.to_csv(index=False).encode("utf-8-sig"),
    file_name=f"wardlume_recommendations_{country_id}.csv",
    mime="text/csv",
    disabled=export_data.empty,
)


# ============================================================
# METHODOLOGY AND LIMITATIONS
# ============================================================

with st.expander("Recommendation methodology and limitations"):

    st.markdown(
        """
        Recommendations are generated by deterministic rules
        applied to the WardLume analytical API.

        **Illustrative screening rules**

        - Strain or workforce pressure of 70 or above:
          high priority.
        - Strain or workforce pressure from 50 to below 70:
          medium priority.
        - Waiting-time increase of at least 10%:
          high priority.
        - Smaller positive waiting-time increase:
          medium priority.
        - Emergency department decline of at least
          5 percentage points: high priority.
        - Historical ICU shock of at least
          15 percentage points: preparedness review.
        - Not recovered: high-priority recovery review.
        - Partial recovery: medium-priority recovery review.
        - Positive modelled peer-benchmark bed-day opportunity:
          operational efficiency review.
        - Supply stress uses the same illustrative
          50 and 70 screening thresholds.
        - Positive demand normalisation proxy:
          further investigation.

        **Limitations**

        - Screening thresholds are illustrative and require
          validation against the challenge data.
        - Recommendations do not establish causality.
        - Priorities are not validated clinical risk scores.
        - Suggested teams and timelines are illustrative.
        - Resource quantities are modelled estimates.
        - Length-of-stay and readmission estimates may overlap.
        - Potential benefits are not guaranteed outcomes.
        - Clinical safety and equitable access take priority
          over resource reduction.
        - Local decision-makers must validate feasibility,
          costs, risks and implementation requirements.
        """
    )

if MOCK_MODE:

    st.warning(
        "Synthetic demonstration data. These recommendations "
        "must not be used for actual healthcare policy "
        "or operational decisions."
    )

st.caption('Recommendations are evidence-informed screening suggestions based on synthetic data. Peer-benchmark opportunities and demand normalisation indicators require validation against local clinical, procurement and operational evidence.')

footer()
