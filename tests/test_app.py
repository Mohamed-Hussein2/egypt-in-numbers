"""Wiring test: run the real Streamlit app, not just the helpers."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def test_latest_tables_follow_country_filter():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.sidebar.multiselect[0].set_value(["Egypt", "Jordan"]).run()
    assert not at.exception

    tables = [t.value for t in at.dataframe if "Latest year" in t.value.columns]
    assert len(tables) == 4
    for table in tables:
        assert set(table["Country"]) == {"Egypt", "Jordan"}
