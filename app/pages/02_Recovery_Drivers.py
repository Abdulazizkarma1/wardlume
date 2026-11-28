
"""WardLume Recovery Drivers analytical module."""

import os

import pandas as pd
import streamlit as st

from components.layout import (
    setup_page,
    page_header,
    footer,
)

from components.charts import coefficient_chart
from wardlume.api import get_drivers


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

setup_page("Recovery Drivers")

page_header(
    "Recovery Drivers",
    (
        "Explore factors associated with healthcare "
        "system performance and recovery."
    ),
)

MOCK_MODE = os.getenv("WARDLUME_MOCK") == "1"


# --------------------------------------------------
# Load analytical results
# --------------------------------------------------

@st.cache_data(ttl=300, show_spinner=False)
def load_drivers(mock_mode: bool):
    return get_drivers()


try:
    with st.spinner("Loading analytical results..."):
        drivers = load_drivers(MOCK_MODE).copy()

except Exception as exc:
    st.error(
        "Recovery driver results are currently unavailable."
    )

    with st.expander("Technical details"):
        st.code(str(exc))

    footer()
    st.stop()


# --------------------------------------------------
# Validate the backend contract
# --------------------------------------------------

required_columns = {
    "term",
    "coef",
    "ci_low",
    "ci_high",
    "p_value",
    "n_obs",
    "interpretation_text",
}

missing_columns = required_columns - set(drivers.columns)

if missing_columns:
    st.error(
        "The analytical results do not match "
        "the expected data contract."
    )

    st.write(
        "Missing columns:",
        ", ".join(sorted(missing_columns)),
    )

    footer()
    st.stop()

numeric_columns = [
    "coef",
    "ci_low",
    "ci_high",
    "p_value",
    "n_obs",
]

for column in numeric_columns:
    drivers[column] = pd.to_numeric(
        drivers[column],
        errors="coerce",
    )

original_count = len(drivers)

drivers = drivers.dropna(
    subset=["term"] + numeric_columns
)

drivers = drivers.loc[
    drivers["p_value"].between(0, 1)
    & drivers["n_obs"].gt(0)
    & drivers["ci_low"].le(drivers["ci_high"])
].copy()

excluded_count = original_count - len(drivers)

if excluded_count:
    st.warning(
        f"{excluded_count} invalid analytical "
        "result(s) were excluded."
    )

if drivers.empty:
    st.info(
        "No valid recovery driver results are available."
    )

    footer()
    st.stop()

drivers["driver_label"] = (
    drivers["term"]
    .astype(str)
    .str.replace("_", " ", regex=False)
    .str.title()
)


# --------------------------------------------------
# Analytical context
# --------------------------------------------------

st.subheader("Understanding recovery drivers")

st.markdown(
    """
    Healthcare system performance may be associated
    with workforce availability, operational capacity,
    resource allocation and other structural factors.

    This module presents estimated statistical
    associations supplied by WardLume's analytical
    backend, including their direction and uncertainty.
    """
)

st.info(
    "Statistical associations do not establish causation. "
    "Coefficient interpretation depends on the model "
    "specification and measurement units. "
    "Coefficient magnitudes across different outcomes "
    "or measurement units are not directly comparable."
)


# --------------------------------------------------
# Interactive analytical filters
# --------------------------------------------------

st.subheader("Explore analytical evidence")

filter_col1, filter_col2, filter_col3 = st.columns(3)

with filter_col1:
    significance_level = st.selectbox(
        "Significance threshold",
        options=[0.01, 0.05, 0.10],
        index=1,
        format_func=lambda value: f"p < {value:.2f}",
    )

with filter_col2:
    direction = st.selectbox(
        "Coefficient direction",
        options=[
            "All directions",
            "Positive",
            "Negative",
            "Neutral",
        ],
    )

with filter_col3:
    significant_only = st.checkbox(
        "Show significant results only",
        value=False,
    )

drivers["significant"] = (
    drivers["p_value"] < significance_level
)

filtered = drivers.copy()

if direction == "Positive":
    filtered = filtered.loc[
        filtered["coef"] > 0
    ]

elif direction == "Negative":
    filtered = filtered.loc[
        filtered["coef"] < 0
    ]

elif direction == "Neutral":
    filtered = filtered.loc[
        filtered["coef"] == 0
    ]

if significant_only:
    filtered = filtered.loc[
        filtered["significant"]
    ]

if filtered.empty:
    st.warning(
        "No analytical results match the selected filters. "
        "Adjust the filters to continue."
    )

    footer()
    st.stop()


# --------------------------------------------------
# Analytical indicators
# --------------------------------------------------

st.subheader("Model evidence summary")

metric1, metric2, metric3, metric4 = st.columns(4)

with metric1:
    st.metric(
        "Model terms",
        len(filtered),
    )

with metric2:
    observation_counts = filtered["n_obs"]

    minimum = int(observation_counts.min())
    maximum = int(observation_counts.max())

    observation_label = (
        str(minimum)
        if minimum == maximum
        else f"{minimum}–{maximum}"
    )

    st.metric(
        "Observations per term",
        observation_label,
    )

with metric3:
    st.metric(
        "Significant terms",
        int(filtered["significant"].sum()),
    )

with metric4:
    st.metric(
        "Positive coefficients",
        int(filtered["coef"].gt(0).sum()),
    )

st.caption(
    f"Significance threshold: p < {significance_level:.2f}. "
    "Observation counts are not summed across model terms."
)


# --------------------------------------------------
# Coefficient forest plot
# --------------------------------------------------

with st.container(border=True):

    st.subheader("Estimated driver coefficients")

    st.altair_chart(
        coefficient_chart(filtered),
        width="stretch",
        theme=None,
    )

    st.caption(
        "Points represent estimated coefficients. "
        "Horizontal lines represent reported confidence "
        "intervals. The dashed vertical line represents "
        "zero association."
    )

    if MOCK_MODE:
        st.caption(
            "Synthetic demonstration data."
        )


# --------------------------------------------------
# Statistical evidence table
# --------------------------------------------------

st.subheader("Statistical evidence")

display_data = filtered[
    [
        "driver_label",
        "coef",
        "ci_low",
        "ci_high",
        "p_value",
        "n_obs",
        "significant",
    ]
].copy()

display_data["significant"] = (
    display_data["significant"].map(
        {
            True: "Yes",
            False: "No",
        }
    )
)

display_data = display_data.sort_values(
    "p_value",
    ascending=True,
)

display_data = display_data.rename(
    columns={
        "driver_label": "Driver",
        "coef": "Coefficient",
        "ci_low": "Lower bound",
        "ci_high": "Upper bound",
        "p_value": "p-value",
        "n_obs": "Observations",
        "significant": "Significant",
    }
)

st.dataframe(
    display_data,
    hide_index=True,
    width="stretch",
    column_config={
        "Coefficient": st.column_config.NumberColumn(
            format="%.4f",
        ),
        "Lower bound": st.column_config.NumberColumn(
            format="%.4f",
        ),
        "Upper bound": st.column_config.NumberColumn(
            format="%.4f",
        ),
        "p-value": st.column_config.NumberColumn(
            format="%.4g",
        ),
        "Observations": st.column_config.NumberColumn(
            format="%d",
        ),
    },
)

export_data = filtered.drop(
    columns=["driver_label"],
    errors="ignore",
)

filename = (
    "wardlume_recovery_drivers_synthetic.csv"
    if MOCK_MODE
    else "wardlume_recovery_drivers.csv"
)

st.download_button(
    label="Download analytical results (CSV)",
    data=export_data.to_csv(
        index=False
    ).encode("utf-8"),
    file_name=filename,
    mime="text/csv",
)


# --------------------------------------------------
# Backend-provided interpretations
# --------------------------------------------------

st.subheader("Driver interpretations")

for _, driver in filtered.sort_values(
    "p_value"
).iterrows():

    with st.expander(
        str(driver["driver_label"]),
        expanded=len(filtered) == 1,
    ):

        coefficient = float(driver["coef"])
        p_value = float(driver["p_value"])

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Coefficient",
                f"{coefficient:.4f}",
            )

        with col2:
            st.metric(
                "p-value",
                f"{p_value:.4g}",
            )

        with col3:
            st.metric(
                "Observations",
                int(driver["n_obs"]),
            )

        st.markdown("**Backend interpretation**")

        interpretation = driver["interpretation_text"]

        if pd.notna(interpretation) and str(
            interpretation
        ).strip():

            st.write(str(interpretation))

        else:
            st.caption(
                "No interpretation was supplied "
                "by the analytical backend."
            )

        if driver["significant"]:
            st.info(
                "This term meets the selected "
                "statistical significance threshold."
            )

        else:
            st.warning(
                "This term does not meet the selected "
                "statistical significance threshold."
            )


# --------------------------------------------------
# Decision-support insight
# --------------------------------------------------

st.subheader("Key analytical insight")

significant_results = filtered.loc[
    filtered["significant"]
]

if significant_results.empty:

    st.info(
        "None of the selected terms meet the current "
        "significance threshold. Further evidence is "
        "needed before drawing operational conclusions."
    )

else:

    strongest_evidence = (
        significant_results
        .sort_values("p_value")
        .iloc[0]
    )

    st.info(
        f"{strongest_evidence['driver_label']} has "
        "the smallest reported p-value among the "
        "selected significant terms "
        f"(p = {strongest_evidence['p_value']:.4g}). "
        "This identifies a candidate for further "
        "investigation, not a proven causal driver."
    )

if MOCK_MODE:
    st.warning(
        "These results are synthetic demonstrations "
        "and must not be used to make real healthcare "
        "policy or operational decisions."
    )


# --------------------------------------------------
# Methodology and limitations
# --------------------------------------------------

with st.expander("Methodology and limitations"):

    st.markdown(
        """
        **Coefficient interpretation**

        A positive coefficient indicates a positive
        estimated association with the modelled outcome.
        A negative coefficient indicates a negative
        estimated association.

        **Confidence intervals**

        Reported intervals describe uncertainty around
        the coefficient estimates. The confidence level
        must be confirmed from the model documentation.

        **Statistical significance**

        The selected p-value threshold is an exploratory
        screening criterion. Statistical significance
        does not establish practical importance.

        **Comparability**

        Raw coefficient magnitudes should not be
        interpreted as relative feature importance
        unless predictor scales are comparable.

        **Causality**

        Observational statistical associations do not
        establish that changing a predictor will cause
        an improvement in healthcare outcomes.

        **Decision support**

        Results should be interpreted alongside model
        diagnostics, data quality, healthcare expertise
        and local operational conditions.
        """
    )

    st.caption(
        "Model specification, outcome definition, "
        "confidence level and validation details must "
        "be confirmed by the modelling team."
    )

footer()
