
"""WardLume healthcare resilience scorecard."""

import os

import streamlit as st

from components.layout import (
    setup_page,
    page_header,
    footer,
)

from components.charts import (
    ranking_chart,
    recovery_chart,
)

from wardlume.api import get_scorecard


setup_page("Resilience Scorecard")

page_header(
    "Resilience Scorecard",
    "Compare healthcare system strain, "
    "workforce pressure and recovery performance.",
)

MOCK_MODE = os.getenv("WARDLUME_MOCK") == "1"

DATA_NOTE = (
    "Synthetic demonstration data."
    if MOCK_MODE
    else "Synthetic challenge dataset; see methodology."
)

try:
    data = get_scorecard()

except (NotImplementedError, FileNotFoundError):
    st.info(
        "The scorecard backend is "
        "currently under development."
    )
    st.stop()

if data.empty:
    st.warning("No scorecard data available.")
    st.stop()


# -------------------------
# FILTERS
# -------------------------

st.subheader("Explore healthcare systems")

f1, f2, f3 = st.columns(3)

income_groups = sorted(
    data["income_group"].dropna().unique()
)

recovery_statuses = sorted(
    data["recovery_status"].dropna().unique()
)

with f1:
    selected_income = st.multiselect(
        "Income group",
        options=income_groups,
        default=income_groups,
    )

with f2:
    selected_status = st.multiselect(
        "Recovery status",
        options=recovery_statuses,
        default=recovery_statuses,
    )

filtered = data[
    data["income_group"].isin(selected_income)
    & data["recovery_status"].isin(
        selected_status
    )
].copy()

with f3:
    country_options = sorted(
        filtered["country_name"].unique()
    )

    selected_countries = st.multiselect(
        "Countries",
        options=country_options,
        placeholder="All matching countries",
    )

if selected_countries:
    filtered = filtered[
        filtered["country_name"].isin(
            selected_countries
        )
    ]

if filtered.empty:
    st.warning(
        "No countries match the selected filters."
    )
    st.stop()


# -------------------------
# KEY PERFORMANCE INDICATORS
# -------------------------

st.subheader("Healthcare resilience indicators")

country_count = filtered["country_id"].nunique()

average_strain = filtered[
    "strain_index_latest"
].mean()

average_workforce = filtered[
    "workforce_pressure_latest"
].mean()

recovered_pct = (
    filtered["recovery_status"]
    .eq("Recovered")
    .mean()
    * 100
)

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "Countries",
    country_count,
)

k2.metric(
    "Average strain index",
    f"{average_strain:.1f}/100",
)

k3.metric(
    "Workforce pressure",
    f"{average_workforce:.1f}/100",
)

k4.metric(
    "Recovered",
    f"{recovered_pct:.1f}%",
)

st.caption(
    "Indices range from 0 to 100. "
    "Higher values indicate greater pressure. "
    "Averages are unweighted across selected countries."
)


# -------------------------
# STRAIN AND RECOVERY
# -------------------------

left, right = st.columns([3, 2])

with left:
    with st.container(border=True):
        st.subheader("Healthcare system strain")

        ranked = filtered.nlargest(
            15,
            "strain_index_latest",
        )

        st.altair_chart(
            ranking_chart(
                ranked,
                "strain_index_latest",
                "Strain index",
            ),
            width="stretch",
        )

        st.caption(DATA_NOTE)

with right:
    with st.container(border=True):
        st.subheader("Recovery status")

        st.altair_chart(
            recovery_chart(filtered),
            width="stretch",
        )

        st.caption(DATA_NOTE)


# -------------------------
# WORKFORCE PRESSURE
# -------------------------

with st.container(border=True):
    st.subheader("Workforce pressure")

    workforce = filtered.nlargest(
        15,
        "workforce_pressure_latest",
    )

    st.altair_chart(
        ranking_chart(
            workforce,
            "workforce_pressure_latest",
            "Workforce pressure index",
            color="#164E63",
        ),
        width="stretch",
    )

    st.caption(DATA_NOTE)


# -------------------------
# WAITING TIME AND ICU SHOCK
# -------------------------

left, right = st.columns(2)

with left:
    with st.container(border=True):
        st.subheader("Waiting-time change")

        st.altair_chart(
            ranking_chart(
                filtered.nlargest(
                    15,
                    "wait_change_pct",
                ),
                "wait_change_pct",
                "Waiting-time change (%)",
            ),
            width="stretch",
        )

        st.caption(
            "Relative to the pre-pandemic average. "
            + DATA_NOTE
        )

with right:
    with st.container(border=True):
        st.subheader("ICU occupancy shock")

        st.altair_chart(
            ranking_chart(
                filtered.nlargest(
                    15,
                    "icu_shock_pts",
                ),
                "icu_shock_pts",
                "ICU shock (percentage points)",
                color="#164E63",
            ),
            width="stretch",
        )

        st.caption(
            "Acute-phase occupancy minus "
            "pre-pandemic occupancy. "
            + DATA_NOTE
        )


# -------------------------
# ANALYTICAL TABLE
# -------------------------

st.subheader("Country performance table")

table = filtered.sort_values(
    "strain_index_latest",
    ascending=False,
)

st.dataframe(
    table,
    hide_index=True,
    width="stretch",
    column_config={
        "country_id": None,
        "country_name": "Country",
        "income_group": "Income group",
        "wait_change_pct": st.column_config.NumberColumn(
            "Wait change (%)",
            format="%.1f%%",
        ),
        "ed_gap_pts": "ED gap (pts)",
        "icu_shock_pts": "ICU shock (pts)",
        "strain_index_latest": "Strain index",
        "workforce_pressure_latest": (
            "Workforce pressure"
        ),
        "recovery_status": "Recovery status",
        "rank_in_income_group": "Income-group rank",
    },
)

st.caption(
    "Rank 1 represents the best performance "
    "within the corresponding income group."
)

st.download_button(
    label="Download filtered scorecard (CSV)",
    data=table.to_csv(index=False).encode("utf-8"),
    file_name=(
        "wardlume_synthetic_scorecard.csv"
        if MOCK_MODE
        else "wardlume_scorecard.csv"
    ),
    mime="text/csv",
)


# -------------------------
# AUTOMATED INSIGHT
# -------------------------

st.subheader("Key analytical insight")

highest_strain = filtered.loc[
    filtered["strain_index_latest"].idxmax()
]

st.info(
    f"{highest_strain['country_name']} has the "
    "highest strain index among the selected "
    f"countries, at "
    f"{highest_strain['strain_index_latest']:.1f}/100. "
    "Further investigation of workforce capacity, "
    "waiting times and resource utilisation "
    "may help identify improvement opportunities."
)

st.caption(
    "Descriptive insight only. "
    "This does not establish causation. "
    + DATA_NOTE
)

footer()
