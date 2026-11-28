
"""WardLume healthcare stress testing module."""

import os

import altair as alt
import pandas as pd
import streamlit as st

from components.layout import setup_page, page_header, footer
from wardlume.api import get_scorecard, run_stress_test


setup_page("Stress Test")

MOCK_MODE = os.getenv("WARDLUME_MOCK") == "1"

TEAL = "#0F766E"
NAVY = "#10263B"
RED = "#B91C1C"
AMBER = "#D97706"


page_header(
    "Healthcare Stress Test",
    "Explore healthcare resilience under hypothetical future shocks.",
)


# ---------------------------------------------------------
# Introduction
# ---------------------------------------------------------

st.subheader("Anticipating healthcare system pressure")

st.write(
    "Explore how healthcare systems could respond to "
    "hypothetical demand shocks, identify potential ICU "
    "capacity breaches and assess estimated recovery periods."
)

st.info(
    "Stress-test results are conditional modelled scenarios, "
    "not predictions of future healthcare events."
)


# ---------------------------------------------------------
# Load available countries
# ---------------------------------------------------------

try:
    scorecard = get_scorecard()
except Exception as exc:
    st.error("Unable to load healthcare system information.")
    st.caption(str(exc))
    st.stop()

if scorecard.empty:
    st.warning("No healthcare systems are currently available.")
    st.stop()

required_country_columns = {
    "country_id",
    "country_name",
    "income_group",
}

missing = required_country_columns - set(scorecard.columns)

if missing:
    st.error(
        "Missing country fields: "
        + ", ".join(sorted(missing))
    )
    st.stop()


# ---------------------------------------------------------
# Scenario configuration
# ---------------------------------------------------------

st.subheader("Configure stress scenario")

with st.container(border=True):

    col1, col2 = st.columns(2)

    with col1:
        shock_scale = st.slider(
            "Shock severity multiplier",
            min_value=0.0,
            max_value=3.0,
            value=1.0,
            step=0.1,
            help=(
                "A multiplier of 1.0 represents the "
                "reference shock defined by the model."
            ),
            key="stress_shock_scale",
        )

    with col2:
        threshold = st.slider(
            "ICU occupancy threshold (%)",
            min_value=60,
            max_value=100,
            value=85,
            step=1,
            help=(
                "Healthcare systems exceeding this "
                "threshold are flagged for review."
            ),
            key="stress_threshold",
        )

    st.caption(
        "The default threshold of 85% is a configurable "
        "team assumption, not a universal clinical standard."
    )

    income_groups = sorted(
        scorecard["income_group"].dropna().unique().tolist()
    )

    selected_groups = st.multiselect(
        "Income groups",
        options=income_groups,
        default=income_groups,
    )

    available = scorecard.loc[
        scorecard["income_group"].isin(selected_groups)
    ].copy()

    country_options = dict(
        zip(
            available["country_id"],
            available["country_name"],
        )
    )

    selected_countries = st.multiselect(
        "Countries",
        options=list(country_options),
        format_func=lambda country_id: country_options[country_id],
        placeholder="All matching countries",
    )

    country_ids = (
        selected_countries
        if selected_countries
        else list(country_options)
    )


if not country_ids:
    st.warning("Select at least one available healthcare system.")
    footer()
    st.stop()


# ---------------------------------------------------------
# Execute public model API
# ---------------------------------------------------------

try:
    with st.spinner("Evaluating healthcare stress scenario..."):
        results = run_stress_test(
            shock_scale=float(shock_scale),
            strain_threshold=float(threshold),
            country_ids=[int(i) for i in country_ids],
        ).copy()

except Exception as exc:
    st.error("The stress-test model could not be executed.")
    st.caption(str(exc))
    st.stop()


required_columns = {
    "country_id",
    "country_name",
    "peak_icu_pct",
    "breaches_threshold",
    "quarters_to_recover",
    "peak_wait_weeks",
}

missing = required_columns - set(results.columns)

if missing:
    st.error(
        "Missing stress-test output fields: "
        + ", ".join(sorted(missing))
    )
    st.stop()

if results.empty:
    st.warning("No scenario results were returned.")
    footer()
    st.stop()


numeric_columns = [
    "peak_icu_pct",
    "quarters_to_recover",
    "peak_wait_weeks",
]

for column in numeric_columns:
    results[column] = pd.to_numeric(
        results[column],
        errors="coerce",
    )

results = results.dropna(
    subset=["country_name", *numeric_columns]
)

if results.empty:
    st.warning("No valid numerical scenario results are available.")
    footer()
    st.stop()

if not results["breaches_threshold"].isin([True, False]).all():
    st.error("Invalid threshold breach values returned by the model.")
    st.stop()

results["breaches_threshold"] = (
    results["breaches_threshold"].astype(bool)
)

results["risk_status"] = results[
    "breaches_threshold"
].map({
    True: "Threshold breached",
    False: "Within threshold",
})

results = results.sort_values(
    "peak_icu_pct",
    ascending=False,
).reset_index(drop=True)


# ---------------------------------------------------------
# Scenario summary
# ---------------------------------------------------------

st.subheader("Scenario impact summary")

country_count = len(results)

breach_count = int(
    results["breaches_threshold"].sum()
)

breach_rate = (
    breach_count / country_count * 100
)

peak_icu = results["peak_icu_pct"].max()

peak_wait = results["peak_wait_weeks"].max()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Countries assessed",
    f"{country_count:,}",
)

col2.metric(
    "Threshold breaches",
    f"{breach_count} / {country_count}",
)

col3.metric(
    "Highest peak ICU",
    f"{peak_icu:.1f}%",
)

col4.metric(
    "Highest peak wait",
    f"{peak_wait:.1f} weeks",
)

st.caption(
    f"Scenario: {shock_scale:.1f}× reference shock | "
    f"ICU threshold: {threshold}% | "
    f"Threshold breach rate: {breach_rate:.1f}%"
)

if breach_count:
    st.warning(
        f"{breach_count} healthcare system(s) exceed "
        "the selected ICU occupancy threshold "
        "under this modelled scenario."
    )
else:
    st.success(
        "No selected healthcare system exceeds "
        "the configured ICU occupancy threshold "
        "under this modelled scenario."
    )


# ---------------------------------------------------------
# ICU occupancy chart
# ---------------------------------------------------------

with st.container(border=True):

    st.subheader("Projected peak ICU occupancy")

    bars = (
        alt.Chart(results)
        .mark_bar(
            size=22,
            cornerRadiusEnd=4,
        )
        .encode(
            x=alt.X(
                "peak_icu_pct:Q",
                title="Peak ICU occupancy (%)",
                scale=alt.Scale(domain=[0, 100]),
                axis=alt.Axis(tickCount=6),
            ),
            y=alt.Y(
                "country_name:N",
                title=None,
                sort=results["country_name"].tolist(),
            ),
            color=alt.Color(
                "risk_status:N",
                title="Scenario status",
                scale=alt.Scale(
                    domain=[
                        "Within threshold",
                        "Threshold breached",
                    ],
                    range=[TEAL, RED],
                ),
            ),
            tooltip=[
                alt.Tooltip(
                    "country_name:N",
                    title="Country",
                ),
                alt.Tooltip(
                    "peak_icu_pct:Q",
                    title="Peak ICU (%)",
                    format=".1f",
                ),
                alt.Tooltip(
                    "risk_status:N",
                    title="Status",
                ),
            ],
        )
    )

    threshold_line = (
        alt.Chart(
            pd.DataFrame({
                "threshold": [threshold],
            })
        )
        .mark_rule(
            color=AMBER,
            strokeDash=[6, 4],
            strokeWidth=2,
        )
        .encode(
            x="threshold:Q",
            tooltip=[
                alt.Tooltip(
                    "threshold:Q",
                    title="ICU threshold (%)",
                )
            ],
        )
    )

    icu_chart = (
        (bars + threshold_line)
        .properties(
            height=max(240, country_count * 30)
        )
        .configure_view(stroke=None)
    )

    st.altair_chart(
        icu_chart,
        width="stretch",
    )

    st.caption(
        "The dashed amber line represents the selected "
        "ICU occupancy threshold."
    )


# ---------------------------------------------------------
# Reusable scenario chart
# ---------------------------------------------------------

def scenario_bar_chart(
    frame,
    metric,
    label,
    color,
):
    ordered = frame.sort_values(
        metric,
        ascending=False,
    )

    return (
        alt.Chart(ordered)
        .mark_bar(
            color=color,
            size=22,
            cornerRadiusEnd=4,
        )
        .encode(
            x=alt.X(
                field=metric,
                type="quantitative",
                title=label,
                scale=alt.Scale(zero=True),
                axis=alt.Axis(tickCount=6),
            ),
            y=alt.Y(
                "country_name:N",
                title=None,
                sort=ordered["country_name"].tolist(),
            ),
            tooltip=[
                alt.Tooltip(
                    "country_name:N",
                    title="Country",
                ),
                alt.Tooltip(
                    field=metric,
                    type="quantitative",
                    title=label,
                    format=".1f",
                ),
            ],
        )
        .properties(
            height=max(240, len(ordered) * 30)
        )
        .configure_view(stroke=None)
    )


# ---------------------------------------------------------
# Recovery and waiting-time charts
# ---------------------------------------------------------

left, right = st.columns(2)

with left:
    with st.container(border=True):

        st.subheader("Estimated recovery duration")

        st.altair_chart(
            scenario_bar_chart(
                results,
                "quarters_to_recover",
                "Estimated recovery quarters",
                TEAL,
            ),
            width="stretch",
        )

        st.caption(
            "Recovery duration follows the analytical "
            "backend's model definition."
        )

with right:
    with st.container(border=True):

        st.subheader("Projected peak waiting time")

        st.altair_chart(
            scenario_bar_chart(
                results,
                "peak_wait_weeks",
                "Peak waiting time (weeks)",
                NAVY,
            ),
            width="stretch",
        )

        st.caption(
            "Estimated peak waiting time under "
            "the selected scenario."
        )


# ---------------------------------------------------------
# Detailed results
# ---------------------------------------------------------

st.subheader("Country-level scenario results")

display = results[
    [
        "country_name",
        "peak_icu_pct",
        "risk_status",
        "quarters_to_recover",
        "peak_wait_weeks",
    ]
].rename(columns={
    "country_name": "Country",
    "peak_icu_pct": "Peak ICU (%)",
    "risk_status": "Scenario status",
    "quarters_to_recover": "Recovery quarters",
    "peak_wait_weeks": "Peak wait (weeks)",
})

st.dataframe(
    display,
    hide_index=True,
    width="stretch",
    column_config={
        "Peak ICU (%)": st.column_config.NumberColumn(
            format="%.1f%%",
        ),
        "Peak wait (weeks)": st.column_config.NumberColumn(
            format="%.2f",
        ),
    },
)

export = results.copy()

export["shock_scale"] = shock_scale
export["icu_threshold_pct"] = threshold
export["data_mode"] = (
    "synthetic" if MOCK_MODE else "production"
)

st.download_button(
    "Download scenario results (CSV)",
    data=export.to_csv(index=False).encode("utf-8"),
    file_name="wardlume_stress_test.csv",
    mime="text/csv",
)


# ---------------------------------------------------------
# Analytical insights
# ---------------------------------------------------------

st.subheader("Key analytical insights")

highest_icu = results.loc[
    results["peak_icu_pct"].idxmax()
]

highest_wait = results.loc[
    results["peak_wait_weeks"].idxmax()
]

longest_recovery = results.loc[
    results["quarters_to_recover"].idxmax()
]

st.info(
    f"**Capacity pressure:** "
    f"{highest_icu['country_name']} records the "
    f"highest modelled peak ICU occupancy "
    f"at {highest_icu['peak_icu_pct']:.1f}%."
)

st.info(
    f"**Waiting-time pressure:** "
    f"{highest_wait['country_name']} records the "
    f"highest modelled peak waiting time "
    f"at {highest_wait['peak_wait_weeks']:.2f} weeks."
)

st.info(
    f"**Recovery duration:** "
    f"{longest_recovery['country_name']} has a "
    f"maximum estimated recovery duration of "
    f"{longest_recovery['quarters_to_recover']:.0f} quarters."
)

if breach_count:

    breached = results.loc[
        results["breaches_threshold"],
        "country_name",
    ].tolist()

    st.warning(
        "**Priority systems for further assessment:** "
        + ", ".join(breached)
        + "."
    )

st.caption(
    "These insights describe modelled scenario outputs "
    "and do not establish causal relationships."
)


# ---------------------------------------------------------
# Methodology and limitations
# ---------------------------------------------------------

with st.expander("Scenario methodology and limitations"):

    st.markdown(
        """
        **Model interface**

        - Scenario calculations are supplied by
          `wardlume.api.run_stress_test()`.
        - Shock severity is expressed relative to the
          model's reference shock.
        - ICU threshold breaches identify systems
          exceeding the selected occupancy threshold.
        - Recovery duration and waiting times are
          estimated by the analytical backend.

        **Limitations**

        - Results depend on model assumptions and
          underlying data quality.
        - National averages may conceal regional
          healthcare inequalities.
        - The selected ICU threshold is configurable.
        - Scenario estimates are not clinical forecasts.
        - Operational decisions require independent
          validation and local healthcare expertise.
        """
    )

if MOCK_MODE:
    st.warning(
        "Synthetic demonstration data. These results "
        "must not be used for actual healthcare policy "
        "or operational decisions."
    )

st.caption('The model uses a maximum recovery horizon of 40 quarters. A result at this limit is capped and must not be interpreted as a confirmed recovery date. The ICU threshold is illustrative.')

footer()
