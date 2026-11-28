"""WardLume automated multipage UI smoke tests."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "app"
ENTRYPOINT = APP_DIR / "Home.py"

PAGES = [
    ENTRYPOINT,
    *sorted((APP_DIR / "pages").glob("*.py")),
]


def test_expected_page_count():
    assert len(PAGES) == 8


@pytest.mark.parametrize(
    "page",
    PAGES,
    ids=[page.stem for page in PAGES],
)
@pytest.mark.parametrize(
    "mock_mode", [True, False],
    ids=["mock", "case"],
)
def test_page_renders_without_exception(
    page,
    monkeypatch,
    mock_mode,
):
    if mock_mode:
        monkeypatch.setenv("WARDLUME_MOCK", "1")
    else:
        if not (
            ROOT / "data/raw/fact_health_performance.csv"
        ).is_file():
            pytest.skip("Challenge data unavailable")

        monkeypatch.delenv(
            "WARDLUME_MOCK", raising=False
        )


    # Always initialise the real application entrypoint.
    app = AppTest.from_file(
        str(ENTRYPOINT),
        default_timeout=60,
    )

    app.run()

    assert not app.exception, (
        f"Entrypoint raised exceptions: "
        f"{[str(e.message) for e in app.exception]}"
    )

    # Navigate within the actual multipage application.
    if page != ENTRYPOINT:
        relative_page = page.relative_to(
            APP_DIR
        ).as_posix()

        app.switch_page(relative_page).run()

    errors = [
        str(exception.message)
        for exception in app.exception
    ]

    assert not errors, (
        f"{page.name} raised exceptions: {errors}"
    )

    assert not app.error, [
        str(error.value) for error in app.error
    ]

    assert any(
        "Synthetic" in str(info.value)
        for info in app.info
    ), "Synthetic-data disclosure missing."
