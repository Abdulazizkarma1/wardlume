
"""WardLume healthcare waste and sustainable resource intelligence."""

import os

import altair as alt
import pandas as pd
import streamlit as st

from components.layout import setup_page, page_header, footer
from components.charts import ranking_chart
from wardlume.api import get_scorecard, get_waste_lens


setup_page("Waste & Supply Lens")

MOCK_MODE = os.getenv("WARDLUME_MOCK") == "1"

TEAL = "#0F766E"
NAVY = "#10263B"
AMBER = "#D97706"
RED = "#B91C1C"


page_header(
    "Waste & Supply Lens",
    "Explore healthcare resource efficiency, supply pressure "
    "and modelled environmental implications.",
)


# ---------------------------------------------------------
# Introduction
# ---------------------------------------------------------

st.subheader("Healthcare resource intelligence")

st.write(
    "Healthcare inefficiencies can increase pressure on hospital "
    "capacity, essential supplies, energy, water and waste "
    "management systems."
)

st.write(
    "WardLume identifies potential resource inefficiencies "
    "and supports sustainable healthcare planning aligned "
    "with Sustainable Development Goal 12."
)

st.info(
    "Environmental and resource quantities are modelled estimates, "
    "not directly measured consumption or waste."
)


# ---------------------------------------------------------
# Load analytical data
# ---------------------------------------------------------

try:
    scorecard = get_scorecard().copy()
    waste = get_waste_lens().copy()

except Exception as exc:
    st.error(
        "Waste and supply intelligence is currently unavailable."
    )
    st.caption(str(exc))
    st.stop()


required_columns = [
    "country_id",
    "avoidable_bed_days_los",
    "avoidable_bed_days_readmit",
    "supply_stress_risk",
    "procurement_exposure_pct",
    "energy_kwh_low",
    "energy_kwh_high",
    "water_m3_low",
    "water_m3_high",
    "waste_kg_low",
    "waste_kg_high",
]

missing = [
    column
    for column in required_columns
    if column not in waste.columns
]

if missing:
    st.error(
        "The waste model output does not match "
        "the application data contract."
    )
    st.write("Missing columns:", missing)
    st.stop()

if waste.empty or scorecard.empty:
    st.warning("No resource intelligence data is available.")
    st.stop()


# ---------------------------------------------------------
# Prepare data
# ---------------------------------------------------------

metadata = scorecard[
    ["country_id", "country_name", "income_group"]
].copy()

try:
    # Use the scorecard as the canonical source of country metadata.
    # Avoid duplicate metadata columns across API contract versions.
    waste_metrics = waste.drop(
        columns=["country_name", "income_group"],
        errors="ignore",
    )

    data = waste_metrics.merge(
        metadata,
        on="country_id",
        how="inner",
        validate="one_to_one",
    )

except pd.errors.MergeError:
    st.error("Duplicate country identifiers detected.")
    st.stop()

if data.empty:
    st.warning("No matching healthcare systems were found.")
    st.stop()

numeric_columns = [
    column
    for column in required_columns
    if column != "country_id"
]

for column in numeric_columns:
    data[column] = pd.to_numeric(
        data[column],
        errors="coerce",
    )

if data[numeric_columns].isna().any().any():
    st.error("The analytical output contains missing numeric values.")
    st.stop()

if not data["supply_stress_risk"].between(0, 100).all():
    st.error("Supply stress values must be between 0 and 100.")
    st.stop()

if not data["procurement_exposure_pct"].between(0, 100).all():
    st.error("Demand normalisation proxy must be between 0 and 100.")
    st.stop()

for low, high in [
    ("energy_kwh_low", "energy_kwh_high"),
    ("water_m3_low", "water_m3_high"),
    ("waste_kg_low", "waste_kg_high"),
]:
    if (
        (data[low] < 0)
        | (data[high] < data[low])
    ).any():
        st.error("Invalid environmental estimate ranges.")
        st.stop()


# ---------------------------------------------------------
# Filters
# ---------------------------------------------------------

st.subheader("Explore resource efficiency")

filter_col1, filter_col2 = st.columns(2)

income_options = sorted(
    data["income_group"].dropna().unique().tolist()
)

with filter_col1:
    selected_groups = st.multiselect(
        "Income groups",
        options=income_options,
        default=income_options,
    )

filtered = data[
    data["income_group"].isin(selected_groups)
].copy()

with filter_col2:
    country_options = sorted(
        filtered["country_name"].unique().tolist()
    )

    selected_countries = st.multiselect(
        "Countries",
        options=country_options,
        placeholder="All matching countries",
    )

if selected_countries:
    filtered = filtered[
        filtered["country_name"].isin(selected_countries)
    ].copy()

if filtered.empty:
    st.warning(
        "No healthcare systems match the selected filters."
    )
    st.stop()


# ---------------------------------------------------------
# Resource efficiency indicators
# ---------------------------------------------------------

st.subheader("Resource efficiency indicators")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Countries assessed",
    filtered["country_id"].nunique(),
)

col2.metric(
    "LOS-related bed-days",
    f"{filtered['avoidable_bed_days_los'].sum():,.0f}",
)

col3.metric(
    "Readmission-related bed-days",
    f"{filtered['avoidable_bed_days_readmit'].sum():,.0f}",
)

col4.metric(
    "Average supply stress",
    f"{filtered['supply_stress_risk'].mean():.1f}/100",
)

st.caption(
    "Modelled estimates. Supply stress is an unweighted "
    "average across selected countries. Length-of-stay "
    "and readmission estimates are presented separately "
    "because potential overlap has not been established."
)


# ---------------------------------------------------------
# Peer-benchmark bed-day opportunities
# ---------------------------------------------------------

st.subheader("Potential hospital capacity inefficiencies")

bed_data = filtered.melt(
    id_vars=["country_name"],
    value_vars=[
        "avoidable_bed_days_los",
        "avoidable_bed_days_readmit",
    ],
    var_name="source",
    value_name="bed_days",
)

bed_data["source"] = bed_data["source"].map({
    "avoidable_bed_days_los": "Length of stay",
    "avoidable_bed_days_readmit": "Readmissions",
})

with st.container(border=True):

    st.markdown("#### Peer-benchmark bed-day opportunity")

    bed_chart = (
        alt.Chart(bed_data)
        .mark_bar(
            cornerRadiusEnd=4,
        )
        .encode(
            x=alt.X(
                "bed_days:Q",
                title="Peer-benchmark bed-day opportunity",
                scale=alt.Scale(zero=True),
            ),
            y=alt.Y(
                "country_name:N",
                title=None,
            ),
            yOffset=alt.YOffset("source:N"),
            color=alt.Color(
                "source:N",
                title="Source of inefficiency",
                scale=alt.Scale(
                    domain=[
                        "Length of stay",
                        "Readmissions",
                    ],
                    range=[TEAL, NAVY],
                ),
            ),
            tooltip=[
                alt.Tooltip(
                    "country_name:N",
                    title="Country",
                ),
                alt.Tooltip(
                    "source:N",
                    title="Source",
                ),
                alt.Tooltip(
                    "bed_days:Q",
                    title="Bed-days",
                    format=",.1f",
                ),
            ],
        )
        .properties(
            height=max(280, len(filtered) * 48)
        )
    )

    st.altair_chart(
        bed_chart,
        width="stretch",
        theme=None,
    )

    st.caption(
        "Modelled estimates of peer-benchmark opportunity "
        "hospital bed-days, separated by source."
    )


# ---------------------------------------------------------
# Supply and procurement intelligence
# ---------------------------------------------------------

st.subheader("Supply and procurement intelligence")

supply_col, procurement_col = st.columns(2)

with supply_col:
    with st.container(border=True):

        st.markdown("#### Supply stress risk")

        st.altair_chart(
            ranking_chart(
                filtered,
                "supply_stress_risk",
                "Supply stress index (0–100)",
                AMBER,
            ),
            width="stretch",
            theme=None,
        )

        st.caption(
            "Higher values indicate greater modelled "
            "supply pressure."
        )

with procurement_col:
    with st.container(border=True):

        st.markdown("#### Demand normalisation proxy")

        st.altair_chart(
            ranking_chart(
                filtered,
                "procurement_exposure_pct",
                "Demand normalisation proxy (%)",
                NAVY,
            ),
            width="stretch",
            theme=None,
        )

        st.caption(
            "Modelled demand normalisation proxy. "
            "This is not a measured procurement loss."
        )


# ---------------------------------------------------------
# Environmental estimates
# ---------------------------------------------------------

st.subheader("Environmental resource implications")

st.caption(
    "Modelled estimate ranges supplied by the analytical backend."
)

if MOCK_MODE:
    st.warning(
        "Environmental quantities in demonstration mode "
        "are synthetic placeholders, not validated estimates."
    )

energy_col, water_col, waste_col = st.columns(3)


def format_range(low_column, high_column, unit):
    low = filtered[low_column].sum()
    high = filtered[high_column].sum()

    return f"{low:,.1f}–{high:,.1f} {unit}"


energy_col.metric(
    "Energy — modelled estimate",
    format_range(
        "energy_kwh_low",
        "energy_kwh_high",
        "kWh",
    ),
)

water_col.metric(
    "Water — modelled estimate",
    format_range(
        "water_m3_low",
        "water_m3_high",
        "m³",
    ),
)

waste_col.metric(
    "Waste — modelled estimate",
    format_range(
        "waste_kg_low",
        "waste_kg_high",
        "kg",
    ),
)

st.caption(
    "Ranges are aggregated across selected countries. "
    "They are not statistical confidence intervals "
    "or guaranteed resource savings."
)


# ---------------------------------------------------------
# Environmental range visualization
# ---------------------------------------------------------

resource_options = {
    "Energy (kWh)": (
        "energy_kwh_low",
        "energy_kwh_high",
    ),
    "Water (m³)": (
        "water_m3_low",
        "water_m3_high",
    ),
    "Healthcare waste (kg)": (
        "waste_kg_low",
        "waste_kg_high",
    ),
}

with st.container(border=True):

    st.markdown("#### Country-level resource estimate ranges")

    resource = st.selectbox(
        "Select resource",
        options=list(resource_options),
    )

    low_field, high_field = resource_options[resource]

    range_data = filtered[
        ["country_name", low_field, high_field]
    ].copy()

    range_data = range_data.rename(columns={
        low_field: "lower_bound",
        high_field: "upper_bound",
    })

    base = alt.Chart(range_data).encode(
        y=alt.Y(
            "country_name:N",
            title=None,
            sort=alt.SortField(
                field="upper_bound",
                order="descending",
            ),
        ),
        tooltip=[
            alt.Tooltip(
                "country_name:N",
                title="Country",
            ),
            alt.Tooltip(
                "lower_bound:Q",
                title="Lower estimate",
                format=",.2f",
            ),
            alt.Tooltip(
                "upper_bound:Q",
                title="Upper estimate",
                format=",.2f",
            ),
        ],
    )

    intervals = base.mark_rule(
        strokeWidth=8,
        color=TEAL,
    ).encode(
        x=alt.X(
            "lower_bound:Q",
            title=f"Modelled estimate — {resource}",
            scale=alt.Scale(zero=True),
        ),
        x2="upper_bound:Q",
    )

    lower_points = base.mark_point(
        filled=True,
        size=65,
        color=NAVY,
    ).encode(
        x="lower_bound:Q"
    )

    upper_points = base.mark_point(
        filled=True,
        size=65,
        color=TEAL,
    ).encode(
        x="upper_bound:Q"
    )

    range_chart = (
        intervals + lower_points + upper_points
    ).properties(
        height=max(280, len(filtered) * 32)
    )

    st.altair_chart(
        range_chart,
        width="stretch",
        theme=None,
    )

    st.caption(
        "Each horizontal interval represents the lower "
        "and upper modelled resource estimate."
    )


# ---------------------------------------------------------
# Detailed analytical table
# ---------------------------------------------------------

st.subheader("Country-level resource intelligence")

table = filtered[
    [
        "country_name",
        "income_group",
        "avoidable_bed_days_los",
        "avoidable_bed_days_readmit",
        "supply_stress_risk",
        "procurement_exposure_pct",
    ]
].sort_values(
    "supply_stress_risk",
    ascending=False,
)

table = table.rename(columns={
    "country_name": "Country",
    "income_group": "Income group",
    "avoidable_bed_days_los": "LOS bed-days",
    "avoidable_bed_days_readmit": "Readmission bed-days",
    "supply_stress_risk": "Supply stress",
    "procurement_exposure_pct": "Demand normalisation proxy (%)",
})

st.dataframe(
    table,
    hide_index=True,
    width="stretch",
)

st.caption(
    "Resource quantities and risk indicators are "
    "modelled estimates."
)

st.download_button(
    label="Download resource intelligence (CSV)",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="wardlume_resource_intelligence.csv",
    mime="text/csv",
)


# ---------------------------------------------------------
# Analytical insights
# ---------------------------------------------------------

st.subheader("Key analytical insights")

highest_supply = filtered.loc[
    filtered["supply_stress_risk"].idxmax()
]

highest_procurement = filtered.loc[
    filtered["procurement_exposure_pct"].idxmax()
]

highest_los = filtered.loc[
    filtered["avoidable_bed_days_los"].idxmax()
]

highest_readmit = filtered.loc[
    filtered["avoidable_bed_days_readmit"].idxmax()
]

st.info(
    f"**Supply pressure:** "
    f"{highest_supply['country_name']} has the highest "
    f"modelled supply stress among selected countries "
    f"({highest_supply['supply_stress_risk']:.1f}/100)."
)

st.info(
    f"**Demand normalisation proxy:** "
    f"{highest_procurement['country_name']} records "
    f"the highest modelled demand normalisation proxy "
    f"({highest_procurement['procurement_exposure_pct']:.1f}%)."
)

st.info(
    f"**Length-of-stay efficiency:** "
    f"{highest_los['country_name']} records a maximum "
    f"modelled LOS-related estimate of "
    f"{highest_los['avoidable_bed_days_los']:,.0f} bed-days."
)

st.info(
    f"**Readmission efficiency:** "
    f"{highest_readmit['country_name']} records a maximum "
    f"modelled readmission-related estimate of "
    f"{highest_readmit['avoidable_bed_days_readmit']:,.0f} bed-days."
)

st.caption(
    "Where countries have identical maximum values, "
    "the first matching country is displayed. "
    "These results are descriptive, not causal."
)


# ---------------------------------------------------------
# SDG 12 alignment
# ---------------------------------------------------------

st.subheader("Contribution to SDG 12")

sdg_col1, sdg_col2, sdg_col3 = st.columns(3)

with sdg_col1:
    with st.container(border=True):
        st.markdown("#### Resource efficiency")
        st.markdown("**Target 12.2**")
        st.write(
            "Identify opportunities to improve the "
            "efficient use of healthcare resources."
        )

with sdg_col2:
    with st.container(border=True):
        st.markdown("#### Waste reduction")
        st.markdown("**Target 12.5**")
        st.write(
            "Explore potential waste prevention and "
            "operational efficiency opportunities."
        )

with sdg_col3:
    with st.container(border=True):
        st.markdown("#### Sustainable procurement")
        st.markdown("**Target 12.7**")
        st.write(
            "Support evidence-informed sustainable "
            "public procurement planning."
        )

st.caption(
    "These are conceptual contributions to SDG targets, "
    "not measurements of official SDG indicators."
)


# ---------------------------------------------------------
# Methodology
# ---------------------------------------------------------

with st.expander("Methodology and limitations"):

    st.markdown(
        """
        - Analytical outputs are obtained through
          the WardLume backend API.
        - Peer-benchmark bed-day opportunities are modelled estimates.
        - Length-of-stay and readmission estimates may overlap.
        - Supply stress is expressed on a 0–100 scale.
        - Demand normalisation proxy does not represent actual losses.
        - Environmental estimates depend on conversion
          factors and applicable system boundaries.
        - Resource ranges are not confidence intervals.
        - Country totals depend on consistent reporting
          periods and comparable measurement units.
        - Results do not establish causal relationships.
        - Clinical safety must take priority over
          resource reduction.
        """
    )

if MOCK_MODE:
    st.warning(
        "Synthetic demonstration data. These results "
        "must not be used for actual healthcare policy "
        "or operational decisions."
    )

st.caption('Bed-day opportunities are peer-benchmark estimates, not clinically validated avoidable admissions. ICU occupancy is used as a proxy for general bed occupancy. The demand normalisation proxy measures post-acute ICU occupancy relative to its acute-phase peak, not purchasing losses or inventory waste. Environmental conversion factors are unverified illustrative assumptions. Resource ranges allow for overlap between bed-day opportunity estimates.')

footer()
