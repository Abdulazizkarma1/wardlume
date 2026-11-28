
"""Reusable WardLume analytical charts."""

import altair as alt
import pandas as pd


TEAL = "#0F766E"
NAVY = "#10263B"
AMBER = "#D97706"
RED = "#B91C1C"

RECOVERY_COLORS = {
    "Recovered": TEAL,
    "Partial": AMBER,
    "Not recovered": RED,
}


def ranking_chart(
    data: pd.DataFrame,
    metric: str,
    label: str,
    color: str = TEAL,
):
    chart_data = data[
        ["country_name", metric]
    ].copy()

    chart_data[metric] = pd.to_numeric(
        chart_data[metric],
        errors="coerce",
    )

    chart_data = chart_data.dropna(
        subset=["country_name", metric]
    )

    chart_data[metric] = chart_data[metric].astype(float)

    chart_data["country_name"] = (
        chart_data["country_name"].astype(str)
    )

    chart_data = chart_data.sort_values(
        metric,
        ascending=False,
    )

    chart_data["baseline"] = 0.0

    chart = (
        alt.Chart(chart_data)
        .mark_bar(
            color=color,
            opacity=1.0,
            size=24,
            cornerRadiusEnd=4,
        )
        .encode(
            x=alt.X(
                field=metric,
                type="quantitative",
                title=label,
                scale=alt.Scale(zero=True),
                axis=alt.Axis(
                    tickCount=6,
                    grid=True,
                    format=".0f",
                ),
            ),
            x2=alt.X2("baseline:Q"),
            y=alt.Y(
                field="country_name",
                type="nominal",
                sort=chart_data[
                    "country_name"
                ].tolist(),
                title=None,
                axis=alt.Axis(
                    labelLimit=180,
                    labelColor=NAVY,
                ),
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
            height=max(220, len(chart_data) * 32),
        )
    )

    return chart


def recovery_chart(data: pd.DataFrame):
    summary = (
        data["recovery_status"]
        .value_counts()
        .rename_axis("status")
        .reset_index(name="countries")
    )

    return (
        alt.Chart(summary)
        .mark_arc(
            innerRadius=55,
            outerRadius=100,
        )
        .encode(
            theta=alt.Theta("countries:Q"),
            color=alt.Color(
                "status:N",
                title="Recovery status",
                scale=alt.Scale(
                    domain=list(RECOVERY_COLORS),
                    range=list(
                        RECOVERY_COLORS.values()
                    ),
                ),
            ),
            tooltip=[
                alt.Tooltip(
                    "status:N",
                    title="Status",
                ),
                alt.Tooltip(
                    "countries:Q",
                    title="Countries",
                ),
            ],
        )
        .properties(height=280)
    )
def coefficient_chart(data: pd.DataFrame):
    """Display estimated coefficients and confidence intervals."""

    chart_data = data.copy()

    chart_data["driver_label"] = (
        chart_data["term"]
        .astype(str)
        .str.replace("_", " ", regex=False)
        .str.title()
    )

    chart_data["direction"] = chart_data["coef"].apply(
        lambda value: (
            "Positive" if value > 0
            else "Negative" if value < 0
            else "Neutral"
        )
    )

    chart_data = chart_data.sort_values(
        "coef",
        ascending=False,
    )

    order = chart_data["driver_label"].tolist()

    base = alt.Chart(chart_data).encode(
        y=alt.Y(
            "driver_label:N",
            title=None,
            sort=order,
            axis=alt.Axis(labelLimit=250),
        )
    )

    intervals = base.mark_rule(
        strokeWidth=3,
        color="#64748B",
    ).encode(
        x=alt.X(
            "ci_low:Q",
            title="Estimated coefficient",
            scale=alt.Scale(zero=True),
        ),
        x2="ci_high:Q",
    )

    points = base.mark_circle(
        size=140,
        opacity=1,
    ).encode(
        x=alt.X(
            "coef:Q",
            title="Estimated coefficient",
        ),
        color=alt.Color(
            "direction:N",
            title="Coefficient direction",
            scale=alt.Scale(
                domain=[
                    "Positive",
                    "Negative",
                    "Neutral",
                ],
                range=[
                    "#0F766E",
                    "#D97706",
                    "#64748B",
                ],
            ),
        ),
        tooltip=[
            alt.Tooltip(
                "driver_label:N",
                title="Driver",
            ),
            alt.Tooltip(
                "coef:Q",
                title="Coefficient",
                format=".4f",
            ),
            alt.Tooltip(
                "ci_low:Q",
                title="Lower bound",
                format=".4f",
            ),
            alt.Tooltip(
                "ci_high:Q",
                title="Upper bound",
                format=".4f",
            ),
            alt.Tooltip(
                "p_value:Q",
                title="p-value",
                format=".4f",
            ),
            alt.Tooltip(
                "n_obs:Q",
                title="Observations",
            ),
        ],
    )

    zero_line = alt.Chart(
        pd.DataFrame({"zero": [0]})
    ).mark_rule(
        color="#94A3B8",
        strokeDash=[5, 5],
        strokeWidth=1.5,
    ).encode(
        x="zero:Q"
    )

    return (
        zero_line + intervals + points
    ).properties(
        height=max(220, len(chart_data) * 48)
    )