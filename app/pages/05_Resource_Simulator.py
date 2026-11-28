
"""WardLume interactive healthcare resource simulator."""

import os
import math

import altair as alt
import pandas as pd
import streamlit as st

from components.layout import setup_page, page_header, footer
from wardlume.api import get_scorecard, run_simulation


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

setup_page("Resource Simulator")

MOCK_MODE = os.getenv("WARDLUME_MOCK") == "1"

NAVY = "#10263B"
TEAL = "#0F766E"
AMBER = "#D97706"
RED = "#B91C1C"

page_header(
    "Resource Simulator",
    "Explore potential healthcare interventions, "
    "operational improvements and sustainable resource savings.",
)


# ---------------------------------------------------------
# Introduction
# ---------------------------------------------------------

st.subheader("From evidence to intervention")

st.write(
    "WardLume enables healthcare decision-makers to explore "
    "how hypothetical changes in workforce capacity, hospital "
    "operations and healthcare expenditure could influence "
    "system performance."
)

st.write(
    "Compare baseline conditions with modelled intervention "
    "scenarios and examine their potential implications "
    "for healthcare resilience and resource efficiency."
)

st.info(
    "Simulation results are conditional modelled estimates. "
    "They are not guaranteed outcomes, causal predictions "
    "or clinical recommendations."
)


# ---------------------------------------------------------
# Load healthcare systems
# ---------------------------------------------------------

try:
    scorecard = get_scorecard().copy()

except Exception as exc:
    st.error(
        "Healthcare system information could not be loaded."
    )
    st.caption(str(exc))
    footer()
    st.stop()


required_columns = {
    "country_id",
    "country_name",
    "income_group",
    "strain_index_latest",
    "workforce_pressure_latest",
    "recovery_status",
}

missing_columns = required_columns - set(scorecard.columns)

if missing_columns:
    st.error(
        "The scorecard does not satisfy the application contract."
    )
    st.caption(
        "Missing columns: "
        + ", ".join(sorted(missing_columns))
    )
    footer()
    st.stop()


if scorecard.empty:
    st.warning("No healthcare systems are available.")
    footer()
    st.stop()


scorecard = scorecard.sort_values("country_name")


# ---------------------------------------------------------
# Healthcare system selection
# ---------------------------------------------------------

st.subheader("Select healthcare system")

income_groups = sorted(
    scorecard["income_group"].dropna().unique().tolist()
)

selected_group = st.selectbox(
    "Income group",
    options=["All income groups"] + income_groups,
)

available = scorecard.copy()

if selected_group != "All income groups":
    available = available.loc[
        available["income_group"].eq(selected_group)
    ]


if available.empty:
    st.warning("No countries match the selected income group.")
    footer()
    st.stop()


country_options = {
    int(row.country_id): row.country_name
    for row in available.itertuples()
}

country_id = st.selectbox(
    "Healthcare system",
    options=list(country_options),
    format_func=lambda value: country_options[value],
)

country = available.loc[
    available["country_id"].eq(country_id)
].iloc[0]

country_name = str(country["country_name"])


# ---------------------------------------------------------
# Healthcare system context
# ---------------------------------------------------------

with st.container(border=True):

    st.markdown(f"### {country_name}")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Income group",
        str(country["income_group"]),
    )

    c2.metric(
        "Latest strain index",
        f"{country['strain_index_latest']:.1f}/100",
    )

    c3.metric(
        "Workforce pressure",
        f"{country['workforce_pressure_latest']:.1f}/100",
    )

    c4.metric(
        "Recovery status",
        str(country["recovery_status"]),
    )

    st.caption(
        "Context indicators are supplied by the "
        "WardLume healthcare resilience scorecard."
    )


# ---------------------------------------------------------
# Intervention configuration
# ---------------------------------------------------------

st.subheader("Configure intervention scenario")

st.caption(
    "Positive workforce and expenditure values represent "
    "increases. Negative length-of-stay and readmission "
    "values represent reductions."
)


SLIDER_KEYS = [
    "sim_nurses",
    "sim_doctors",
    "sim_los",
    "sim_readmission",
    "sim_spend",
]

PRESETS = {
    "Baseline — no intervention": (0, 0, 0.0, 0.0, 0),
    "Workforce strengthening": (15, 10, 0.0, 0.0, 5),
    "Operational efficiency": (0, 0, -0.5, -1.0, 0),
    "Integrated resilience": (10, 10, -0.5, -1.0, 10),
}


for key in SLIDER_KEYS:
    if key not in st.session_state:
        st.session_state[key] = (
            0.0
            if key in ("sim_los", "sim_readmission")
            else 0
        )


def apply_preset():
    """Apply illustrative intervention settings."""

    selected = st.session_state["sim_preset"]

    for key, value in zip(
        SLIDER_KEYS,
        PRESETS[selected],
    ):
        st.session_state[key] = value


def reset_interventions():
    """Restore the zero-intervention baseline."""

    st.session_state["sim_preset"] = (
        "Baseline — no intervention"
    )

    apply_preset()


with st.container(border=True):

    p1, p2 = st.columns([3, 1])

    with p1:
        st.selectbox(
            "Illustrative intervention preset",
            options=list(PRESETS),
            key="sim_preset",
            on_change=apply_preset,
        )

    with p2:
        st.button(
            "Reset interventions",
            on_click=reset_interventions,
            width="stretch",
        )

    st.caption(
        "Presets are illustrative configurations, "
        "not recommended policy targets."
    )

    st.markdown("#### Workforce capacity")

    c1, c2 = st.columns(2)

    with c1:
        nurses_pct = st.slider(
            "Nursing workforce change (%)",
            min_value=-20,
            max_value=30,
            step=1,
            key="sim_nurses",
            help=(
                "Hypothetical percentage change "
                "in nursing workforce capacity."
            ),
        )

    with c2:
        doctors_pct = st.slider(
            "Physician workforce change (%)",
            min_value=-20,
            max_value=30,
            step=1,
            key="sim_doctors",
            help=(
                "Hypothetical percentage change "
                "in physician workforce capacity."
            ),
        )

    st.divider()

    st.markdown("#### Hospital operational efficiency")

    c3, c4 = st.columns(2)

    with c3:
        los_days_delta = st.slider(
            "Length-of-stay change (days)",
            min_value=-2.0,
            max_value=2.0,
            step=0.1,
            key="sim_los",
            help=(
                "Absolute change in average hospital "
                "length of stay, measured in days."
            ),
        )

    with c4:
        readmission_pts_delta = st.slider(
            "Readmission rate change (percentage points)",
            min_value=-5.0,
            max_value=5.0,
            step=0.5,
            key="sim_readmission",
            help=(
                "Absolute percentage-point change "
                "in the readmission rate."
            ),
        )

    st.divider()

    st.markdown("#### Healthcare investment")

    spend_pct = st.slider(
        "Healthcare expenditure change (%)",
        min_value=-20,
        max_value=30,
        step=1,
        key="sim_spend",
        help=(
            "Hypothetical percentage change "
            "in healthcare expenditure."
        ),
    )


levers = {
    "nurses_pct": nurses_pct,
    "doctors_pct": doctors_pct,
    "los_days_delta": los_days_delta,
    "readmission_pts_delta": readmission_pts_delta,
    "spend_pct": spend_pct,
}


if all(value == 0 for value in levers.values()):
    st.info(
        "No intervention is currently applied. "
        "The scenario should reproduce baseline conditions."
    )


# ---------------------------------------------------------
# Execute analytical backend
# ---------------------------------------------------------

try:

    with st.spinner("Evaluating intervention scenario..."):
        result = run_simulation(
            country_id=int(country_id),
            levers=levers,
        )

except Exception as exc:
    st.error(
        "The analytical backend could not evaluate "
        "the selected intervention scenario."
    )
    st.caption(str(exc))
    footer()
    st.stop()


# ---------------------------------------------------------
# Validate simulation output
# ---------------------------------------------------------

METRICS = {
    "wait_weeks": {
        "label": "Waiting time",
        "unit": "weeks",
    },
    "strain_index": {
        "label": "Healthcare strain",
        "unit": "index points",
    },
    "bed_days_used": {
        "label": "Estimated occupied bed-days",
        "unit": "bed-days",
    },
}


try:

    baseline = {
        key: float(result.baseline[key])
        for key in METRICS
    }

    scenario = {
        key: float(result.scenario[key])
        for key in METRICS
    }

    delta = {
        key: float(result.delta[key])
        for key in METRICS
    }

    bed_days_freed = float(result.bed_days_freed)

    values = (
        list(baseline.values())
        + list(scenario.values())
        + list(delta.values())
        + [bed_days_freed]
    )

    if not all(math.isfinite(value) for value in values):
        raise ValueError("Non-finite simulation values.")

    if any(value < 0 for value in baseline.values()):
        raise ValueError("Negative baseline values.")

    if any(value < 0 for value in scenario.values()):
        raise ValueError("Negative scenario values.")

    if bed_days_freed < 0:
        raise ValueError("Negative freed bed-days.")

    if not (
        0 <= baseline["strain_index"] <= 100
        and 0 <= scenario["strain_index"] <= 100
    ):
        raise ValueError("Strain index outside 0–100.")

    for key in METRICS:
        if not math.isclose(
            scenario[key] - baseline[key],
            delta[key],
            rel_tol=1e-6,
            abs_tol=1e-6,
        ):
            raise ValueError(
                f"Inconsistent simulation delta: {key}"
            )

except (AttributeError, KeyError, TypeError, ValueError) as exc:

    st.error(
        "The simulation output does not satisfy "
        "the application contract."
    )

    st.caption(str(exc))
    footer()
    st.stop()


# ---------------------------------------------------------
# Scenario impact summary
# ---------------------------------------------------------

st.subheader("Scenario impact summary")

st.caption(
    f"Selected healthcare system: {country_name} | "
    "All scenario outputs are modelled estimates."
)

m1, m2, m3, m4 = st.columns(4)

m1.metric(
    "Scenario waiting time",
    f"{scenario['wait_weeks']:.2f} weeks",
    delta=f"{delta['wait_weeks']:+.2f} weeks",
    delta_color="inverse",
)

m2.metric(
    "Scenario strain index",
    f"{scenario['strain_index']:.1f}/100",
    delta=f"{delta['strain_index']:+.1f} pts",
    delta_color="inverse",
)

m3.metric(
    "Scenario occupied bed-days",
    f"{scenario['bed_days_used']:,.1f}",
    delta=f"{delta['bed_days_used']:+,.1f}",
    delta_color="off",
)

m4.metric(
    "Potential bed-days freed",
    f"{bed_days_freed:,.1f}",
)

st.caption(
    "Changes are calculated relative to the baseline. "
    "Reduced bed-day utilisation is not automatically "
    "beneficial unless clinical safety and access "
    "are maintained."
)


# ---------------------------------------------------------
# Baseline versus scenario visualisation
# ---------------------------------------------------------

st.subheader("Baseline versus intervention scenario")


def comparison_chart(metric_key):
    """Create a unit-specific scenario comparison chart."""

    metadata = METRICS[metric_key]

    chart_data = pd.DataFrame(
        {
            "Condition": ["Baseline", "Scenario"],
            "Value": [
                baseline[metric_key],
                scenario[metric_key],
            ],
        }
    )

    return (
        alt.Chart(chart_data)
        .mark_bar(
            size=55,
            cornerRadiusTopLeft=5,
            cornerRadiusTopRight=5,
        )
        .encode(
            x=alt.X(
                "Condition:N",
                title=None,
                sort=["Baseline", "Scenario"],
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y(
                "Value:Q",
                title=metadata["unit"],
                scale=(
                    alt.Scale(domain=[0, 100])
                    if metric_key == "strain_index"
                    else alt.Scale(zero=True)
                ),
            ),
            color=alt.Color(
                "Condition:N",
                scale=alt.Scale(
                    domain=["Baseline", "Scenario"],
                    range=[NAVY, TEAL],
                ),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Condition:N"),
                alt.Tooltip(
                    "Value:Q",
                    title=metadata["label"],
                    format=",.2f",
                ),
            ],
        )
        .properties(height=240)
    )


chart_columns = st.columns(3)

for column, metric_key in zip(
    chart_columns,
    METRICS,
):

    with column:

        with st.container(border=True):

            st.markdown(
                f"#### {METRICS[metric_key]['label']}"
            )

            st.altair_chart(
                comparison_chart(metric_key),
                width="stretch",
            )

            st.caption(
                f"Modelled change: "
                f"{delta[metric_key]:+,.2f} "
                f"{METRICS[metric_key]['unit']}"
            )


# ---------------------------------------------------------
# Detailed scenario comparison
# ---------------------------------------------------------

st.subheader("Detailed intervention results")

comparison = pd.DataFrame(
    [
        {
            "Indicator": metadata["label"],
            "Unit": metadata["unit"],
            "Baseline": baseline[key],
            "Scenario": scenario[key],
            "Change": delta[key],
            "Change (%)": (
                100 * delta[key] / baseline[key]
                if baseline[key] != 0
                else None
            ),
        }
        for key, metadata in METRICS.items()
    ]
)

st.dataframe(
    comparison,
    hide_index=True,
    width="stretch",
    column_config={
        "Baseline": st.column_config.NumberColumn(
            format="%.2f"
        ),
        "Scenario": st.column_config.NumberColumn(
            format="%.2f"
        ),
        "Change": st.column_config.NumberColumn(
            format="%.2f"
        ),
        "Change (%)": st.column_config.NumberColumn(
            format="%.2f"
        ),
    },
)

st.caption(
    "Percentage change is undefined when the baseline is zero."
)


# ---------------------------------------------------------
# Sustainability implications
# ---------------------------------------------------------

st.subheader("Potential environmental resource implications")

st.write(
    "Potential changes in hospital resource utilisation "
    "may have implications for energy consumption, "
    "water consumption and healthcare waste generation."
)

st.info(
    "Environmental quantities are modelled estimates "
    "rather than directly measured or guaranteed savings."
)

RESOURCE_METADATA = {
    "energy_kwh": ("Energy", "kWh"),
    "water_m3": ("Water", "m³"),
    "waste_kg": ("Waste", "kg"),
}


def validated_range(key):
    """Return a valid backend estimate range or None."""

    try:
        low, high = result.resource_ranges[key]

        low = float(low)
        high = float(high)

        if not (
            math.isfinite(low)
            and math.isfinite(high)
            and 0 <= low <= high
        ):
            return None

        return low, high

    except (
        AttributeError,
        KeyError,
        TypeError,
        ValueError,
    ):
        return None


resource_rows = []

resource_columns = st.columns(3)

for column, (key, metadata) in zip(
    resource_columns,
    RESOURCE_METADATA.items(),
):

    label, unit = metadata

    estimate = validated_range(key)

    if MOCK_MODE:
        display = "Not estimated"
        status = "Synthetic placeholder"

    elif estimate is None:
        display = "Unavailable"
        status = "Missing or invalid estimate"

    else:
        low, high = estimate

        display = (
            f"{low:,.2f}–{high:,.2f} {unit}"
        )

        status = "Modelled estimate"

    column.metric(
        f"{label} — modelled estimate",
        display,
    )

    resource_rows.append(
        {
            "Resource": label,
            "Unit": unit,
            "Lower estimate": (
                estimate[0]
                if estimate is not None and not MOCK_MODE
                else None
            ),
            "Upper estimate": (
                estimate[1]
                if estimate is not None and not MOCK_MODE
                else None
            ),
            "Status": status,
        }
    )


if MOCK_MODE:
    st.warning(
        "The synthetic simulation backend returns "
        "placeholder environmental ranges. These are "
        "not validated estimates and are not displayed "
        "as actual resource savings."
    )


st.caption(
    "Resource ranges depend on backend conversion "
    "factors and applicable system boundaries. "
    "They are not statistical confidence intervals."
)


# ---------------------------------------------------------
# Analytical insights
# ---------------------------------------------------------

st.subheader("Key scenario insights")

if delta["wait_weeks"] < -1e-6:

    st.info(
        f"**Waiting-time improvement:** The selected "
        f"scenario produces a modelled reduction of "
        f"{abs(delta['wait_weeks']):.2f} weeks."
    )

elif delta["wait_weeks"] > 1e-6:

    st.warning(
        f"**Waiting-time pressure:** The selected "
        f"scenario increases modelled waiting time by "
        f"{delta['wait_weeks']:.2f} weeks."
    )

else:

    st.info(
        "**Waiting time:** No modelled change "
        "relative to the baseline."
    )


if delta["strain_index"] < -1e-6:

    st.info(
        f"**Healthcare resilience:** The scenario "
        f"reduces the modelled strain index by "
        f"{abs(delta['strain_index']):.1f} points."
    )

elif delta["strain_index"] > 1e-6:

    st.warning(
        f"**Healthcare strain:** The scenario "
        f"increases the modelled strain index by "
        f"{delta['strain_index']:.1f} points."
    )

else:

    st.info(
        "**Healthcare strain:** No modelled change "
        "relative to the baseline."
    )


if bed_days_freed > 0:

    st.info(
        f"**Potential capacity opportunity:** "
        f"{bed_days_freed:,.1f} bed-days could be freed "
        f"under the selected modelled scenario, "
        f"subject to clinical and operational validation."
    )

else:

    st.info(
        "**Hospital capacity:** No positive bed-day "
        "release is reported by the analytical backend."
    )


# ---------------------------------------------------------
# SDG 12 contribution
# ---------------------------------------------------------

st.subheader("Contribution to SDG 12")

c1, c2, c3 = st.columns(3)

with c1:
    with st.container(border=True):
        st.markdown("#### Resource efficiency")
        st.markdown("**Target 12.2**")
        st.write(
            "Explore opportunities to improve "
            "healthcare resource utilisation."
        )

with c2:
    with st.container(border=True):
        st.markdown("#### Waste prevention")
        st.markdown("**Target 12.5**")
        st.write(
            "Assess potential resource implications "
            "of operational improvements."
        )

with c3:
    with st.container(border=True):
        st.markdown("#### Sustainable planning")
        st.markdown("**Target 12.7**")
        st.write(
            "Support evidence-informed planning "
            "and sustainable procurement discussions."
        )

st.caption(
    "These are conceptual contributions to SDG targets, "
    "not measurements of official SDG indicators."
)


# ---------------------------------------------------------
# Download scenario results
# ---------------------------------------------------------

st.subheader("Export intervention scenario")

export_rows = []

for key, metadata in METRICS.items():

    export_rows.append(
        {
            "country_id": country_id,
            "country_name": country_name,
            "metric": key,
            "unit": metadata["unit"],
            "baseline": baseline[key],
            "scenario": scenario[key],
            "delta": delta[key],
            "bed_days_freed": bed_days_freed,
            "demonstration_mode": MOCK_MODE,
            "result_type": "Modelled estimate",
            **levers,
        }
    )


export_data = pd.DataFrame(export_rows)

resources_export = pd.DataFrame(resource_rows)

resources_export.insert(
    0, "country_name", country_name
)

resources_export["demonstration_mode"] = MOCK_MODE

for key, value in levers.items():
    resources_export[key] = value


d1, d2 = st.columns(2)

with d1:

    st.download_button(
        "Download scenario results (CSV)",
        data=export_data.to_csv(index=False).encode("utf-8"),
        file_name=(
            f"wardlume_scenario_{country_id}.csv"
        ),
        mime="text/csv",
        width="stretch",
    )

with d2:

    st.download_button(
        "Download resource estimates (CSV)",
        data=resources_export.to_csv(
            index=False
        ).encode("utf-8"),
        file_name=(
            f"wardlume_resources_{country_id}.csv"
        ),
        mime="text/csv",
        width="stretch",
    )


# ---------------------------------------------------------
# Methodology and limitations
# ---------------------------------------------------------

with st.expander("Methodology and limitations"):

    st.markdown(
        """
        - Intervention results are obtained through the
          WardLume analytical backend API.
        - Workforce and expenditure changes are expressed
          as relative percentages.
        - Length-of-stay changes are expressed in days.
        - Readmission changes are expressed in percentage
          points.
        - Scenario changes are relative to the backend
          baseline.
        - Slider bounds and presets are illustrative
          application settings, not validated policy limits.
        - Modelled relationships may not generalise across
          healthcare systems.
        - Environmental estimates depend on conversion
          factors and applicable system boundaries.
        - Resource estimate ranges are not statistical
          confidence intervals.
        - Bed-day reductions must not compromise patient
          safety, access or quality of care.
        - Simulation results do not establish causation.
        """
    )

    st.markdown("**Backend caveats**")

    caveats = getattr(result, "caveats", []) or []

    if caveats:
        for caveat in caveats:
            st.write(f"• {caveat}")

    else:
        st.caption(
            "No additional backend caveats were supplied."
        )


if MOCK_MODE:

    st.warning(
        "Synthetic demonstration data. These results "
        "must not be used for actual healthcare policy "
        "or operational decisions."
    )


st.caption('Scenario results are hypothetical. Estimated occupied bed-days use ICU occupancy as a proxy. Intervention limits are illustrative modelling constraints, not clinical standards. Environmental conversion factors are unverified assumptions. Resource estimates are not realised savings.')

footer()
