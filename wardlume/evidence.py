
"""Descriptive evidence for the official challenge.

All healthcare observations are synthetic.
Country aggregates use the existing population-weighted
regional loader. Cross-country summaries give each
included country equal weight.
"""

import pandas as pd

from . import _loader as loader


def build_evidence():
    config = loader.assumptions()
    annual, quarter = loader.tables(config)

    quarter = loader.respiratory_quarters(
        quarter, config
    )

    workforce = loader.raw("workforce")
    country = loader.raw("country")

    annual = annual.copy()
    quarter = quarter.copy()

    results = {}

    # AREA 1: Pandemic shock

    baseline = loader.period(
        quarter, "baseline_period", config
    )

    acute = loader.period(
        quarter, "acute_period", config
    )

    pre_icu = baseline.groupby(
        "country_name"
    )["icu_occupancy_pct"].mean()

    acute_icu = acute.groupby(
        "country_name"
    )["icu_occupancy_pct"].mean()

    icu = pd.concat(
        [
            pre_icu.rename("baseline_icu_pct"),
            acute_icu.rename("acute_icu_pct"),
        ],
        axis=1,
    )

    icu["change_pp"] = (
        icu["acute_icu_pct"]
        - icu["baseline_icu_pct"]
    )

    results["icu_shock"] = (
        icu.reset_index()
        .sort_values("change_pp", ascending=False)
    )

    results["ed_quarterly"] = (
        quarter.groupby(
            "year_quarter", as_index=False
        )["ed_4hr_pct"].mean()
        .sort_values("year_quarter")
    )

    respiratory = (
        quarter.groupby(
            "year_quarter", as_index=False
        )["respiratory_illness_pct"].mean()
        .sort_values("year_quarter")
    )

    respiratory_baseline = (
        baseline.groupby("country_id")
        ["respiratory_illness_pct"].mean().mean()
    )

    respiratory["baseline_pct"] = (
        respiratory_baseline
    )

    respiratory["difference_pp"] = (
        respiratory["respiratory_illness_pct"]
        - respiratory_baseline
    )

    results["respiratory_quarterly"] = respiratory

    # AREA 2: Elective backlog

    elective = annual.loc[
        annual["year"].isin([2019, 2021])
    ].pivot(
        index="country_name",
        columns="year",
        values="elective_wait_weeks",
    )

    elective = elective.rename(
        columns={
            2019: "wait_2019_weeks",
            2021: "wait_2021_weeks",
        }
    )

    elective["change_weeks"] = (
        elective["wait_2021_weeks"]
        - elective["wait_2019_weeks"]
    )

    elective["change_pct"] = (
        elective["change_weeks"]
        / elective["wait_2019_weeks"] * 100
    )

    results["elective_backlog"] = (
        elective.reset_index()
        .sort_values("change_pct", ascending=False)
    )

    # Illustrative descriptive grouping
    # using 25-percentage-point intervals.

    results["elective_change_groups"] = (
        pd.cut(
            elective["change_pct"],
            bins=[
                -float("inf"),
                0, 25, 50, 75, 100,
                float("inf"),
            ],
            labels=[
                "No increase",
                "0-25%",
                "25-50%",
                "50-75%",
                "75-100%",
                "Above 100%",
            ],
        )
        .value_counts(sort=False)
        .rename_axis("change_group")
        .reset_index(name="countries")
    )

    recovery_countries = [
        "SWE", "NOR", "DNK", "FIN", "DEU"
    ]

    results["europe_recovery"] = quarter.loc[
        quarter["iso3"].isin(recovery_countries)
        & quarter["year"].gt(2021),
        [
            "country_name",
            "year_quarter",
            "elective_wait_weeks",
        ],
    ].sort_values(
        ["country_name", "year_quarter"]
    )

    # Shared UK versus EU comparison.

    def uk_eu(metric):
        uk = annual.loc[
            annual["iso3"].eq("GBR"),
            ["year", metric],
        ].set_index("year")[metric]

        eu = annual.loc[
            annual["is_eu_member"].eq(True)
        ].groupby("year")[metric].mean()

        frame = pd.concat(
            [
                uk.rename("United Kingdom"),
                eu.rename("EU sample mean"),
            ],
            axis=1,
        ).reset_index()

        frame["gap"] = (
            frame["United Kingdom"]
            - frame["EU sample mean"]
        )

        return frame

    uk_wait = uk_eu("elective_wait_weeks")

    uk_wait["UK 2019 baseline"] = float(
        uk_wait.loc[
            uk_wait["year"].eq(2019),
            "United Kingdom",
        ].iloc[0]
    )

    results["uk_eu_wait"] = uk_wait

    # AREA 3: Health spending

    spending = uk_eu(
        "health_spend_per_capita_usd"
    )

    results["uk_eu_spending"] = spending

    results["spending_period_average"] = (
        spending[
            ["United Kingdom", "EU sample mean"]
        ].mean()
        .rename_axis("group")
        .reset_index(name="usd_per_person")
    )

    # AREA 4: Workforce strain

    results["burnout_annual"] = (
        annual.groupby(
            "year", as_index=False
        )["burnout_index"].mean()
    )

    workforce = workforce.merge(
        country[
            ["country_id", "country_name",
             "income_group"]
        ],
        on="country_id",
        how="left",
        validate="many_to_one",
    )

    results["vacancy_burnout"] = workforce[
        [
            "system_id",
            "country_name",
            "survey_year",
            "vacancy_rate_pct",
            "burnout_index",
        ]
    ].copy()

    results["uk_eu_vacancy"] = uk_eu(
        "vacancy_rate_pct"
    )

    uk_burnout = annual.loc[
        annual["iso3"].eq("GBR")
        & annual["year"].ge(2022)
    ].set_index("year")["burnout_index"]

    peer_burnout = annual.loc[
        annual["income_group"].eq("High income")
        & annual["iso3"].ne("GBR")
        & annual["year"].ge(2022)
    ].groupby("year")["burnout_index"].mean()

    results["uk_peer_burnout"] = pd.concat(
        [
            uk_burnout.rename("United Kingdom"),
            peer_burnout.rename(
                "Other high-income countries"
            ),
        ],
        axis=1,
    ).reset_index()

    # AREA 5: Long-running disease trends

    for metric, key in [
        (
            "cardiovascular_prevalence_pct",
            "cardiovascular_trends",
        ),
        (
            "diabetes_prevalence_pct",
            "diabetes_trends",
        ),
    ]:
        results[key] = (
            annual.groupby(
                ["year", "who_region"],
                as_index=False,
            )[metric].mean()
        )

    results["cancer_trends"] = (
        annual.loc[
            annual["income_group"].isin(
                ["High income", "Low income"]
            )
        ].groupby(
            ["year", "income_group"],
            as_index=False,
        )["cancer_incidence_per_100k"].mean()
    )

    return results
