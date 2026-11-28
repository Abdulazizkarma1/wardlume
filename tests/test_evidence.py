"""Regression tests for official challenge evidence."""

from pathlib import Path

import pytest

from wardlume.evidence import build_evidence


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def evidence():
    if not (
        ROOT / "data/raw/fact_health_performance.csv"
    ).is_file():
        pytest.skip("Challenge data unavailable")

    return build_evidence()


EXPECTED_ROWS = {
    "icu_shock": 32,
    "ed_quarterly": 28,
    "respiratory_quarterly": 28,
    "elective_backlog": 32,
    "elective_change_groups": 6,
    "europe_recovery": 60,
    "uk_eu_wait": 7,
    "uk_eu_spending": 7,
    "spending_period_average": 2,
    "burnout_annual": 7,
    "vacancy_burnout": 1484,
    "uk_eu_vacancy": 7,
    "uk_peer_burnout": 3,
    "cardiovascular_trends": 42,
    "diabetes_trends": 42,
    "cancer_trends": 14,
}


def test_expected_tables(evidence):
    assert set(evidence) == set(EXPECTED_ROWS)


@pytest.mark.parametrize(
    "name,rows", EXPECTED_ROWS.items()
)
def test_table_integrity(evidence, name, rows):
    frame = evidence[name]

    assert len(frame) == rows
    assert not frame.isna().any().any()
    assert not frame.duplicated().any()


def test_icu_shock(evidence):
    frame = evidence["icu_shock"]

    assert frame["change_pp"].gt(0).all()

    assert frame.iloc[0]["country_name"] == "Egypt"

    assert frame.iloc[0]["change_pp"] == pytest.approx(
        20.119, abs=0.01
    )


def test_ed_lowest_quarter(evidence):
    frame = evidence["ed_quarterly"]

    worst = frame.loc[frame["ed_4hr_pct"].idxmin()]

    assert worst["year_quarter"] == "2022Q3"

    assert worst["ed_4hr_pct"] == pytest.approx(
        63.013, abs=0.01
    )


def test_respiratory_recovery(evidence):
    frame = evidence["respiratory_quarterly"]

    recovered = frame.loc[
        frame["year_quarter"].gt("2021Q3")
        & frame["difference_pp"].le(0)
    ]

    assert recovered.iloc[0]["year_quarter"] == "2023Q1"

    assert frame.loc[
        frame["year_quarter"].ge("2023Q1"),
        "difference_pp",
    ].le(0).all()


def test_elective_backlog(evidence):
    frame = evidence["elective_backlog"]

    assert frame["change_pct"].gt(0).all()
    assert frame["change_pct"].gt(100).sum() == 9

    assert frame.iloc[0]["country_name"] == "France"

    assert frame.iloc[0]["change_pct"] == pytest.approx(
        220.713, abs=0.01
    )


def test_elective_group_counts(evidence):
    frame = evidence["elective_change_groups"]

    assert frame["countries"].sum() == 32
    assert frame["countries"].tolist() == [
        0, 4, 1, 6, 12, 9
    ]


def test_europe_recovery(evidence):
    frame = evidence["europe_recovery"]

    assert set(frame["country_name"]) == {
        "Germany", "Sweden", "Norway",
        "Denmark", "Finland"
    }

    assert frame.groupby(
        "country_name"
    ).size().eq(12).all()


def test_uk_wait_gap(evidence):
    frame = evidence["uk_eu_wait"]

    latest = frame.loc[
        frame["year"].eq(2024)
    ].iloc[0]

    assert latest["gap"] == pytest.approx(
        3.915, abs=0.01
    )


def test_spending_gap(evidence):
    frame = evidence["uk_eu_spending"]

    assert frame["gap"].lt(0).all()


def test_burnout_peak(evidence):
    frame = evidence["burnout_annual"]

    peak = frame.loc[frame["burnout_index"].idxmax()]

    assert peak["year"] == 2022

    assert peak["burnout_index"] == pytest.approx(
        72.221, abs=0.01
    )


def test_vacancy_burnout_relationship(evidence):
    frame = evidence["vacancy_burnout"]

    assert frame["system_id"].nunique() == 212

    assert not frame.duplicated(
        ["system_id", "survey_year"]
    ).any()

    pearson = frame["vacancy_rate_pct"].corr(
        frame["burnout_index"]
    )

    spearman = frame["vacancy_rate_pct"].corr(
        frame["burnout_index"], method="spearman"
    )

    assert pearson == pytest.approx(0.580, abs=0.01)
    assert spearman == pytest.approx(0.595, abs=0.01)


@pytest.mark.parametrize(
    "key,metric",
    [
        (
            "cardiovascular_trends",
            "cardiovascular_prevalence_pct",
        ),
        (
            "diabetes_trends",
            "diabetes_prevalence_pct",
        ),
    ],
)
def test_disease_trends(evidence, key, metric):
    frame = evidence[key].pivot(
        index="who_region",
        columns="year",
        values=metric,
    )

    assert len(frame) == 6
    assert (frame[2024] > frame[2018]).all()


def test_recorded_cancer_comparison(evidence):
    frame = evidence["cancer_trends"].pivot(
        index="year",
        columns="income_group",
        values="cancer_incidence_per_100k",
    )

    assert (
        frame["High income"] > frame["Low income"]
    ).all()

    assert frame.loc[2024, "High income"] > (
        frame.loc[2018, "High income"]
    )


