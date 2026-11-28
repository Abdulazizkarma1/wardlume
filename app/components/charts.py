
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
