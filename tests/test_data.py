import pandas as pd
import pytest

from src.data import clean, load_snapshot


def test_clean_drops_missing_values(sample_df):
    extra = pd.DataFrame(
        [["EGY", "Egypt", 2021, "X", "GDP per capita", "US$", None]],
        columns=sample_df.columns,
    )
    extra["value"] = extra["value"].astype(float)
    messy = pd.concat([sample_df, extra], ignore_index=True)
    cleaned = clean(messy)
    assert len(cleaned) == len(sample_df)
    assert cleaned["value"].notna().all()


def test_clean_removes_duplicates(sample_df):
    doubled = pd.concat([sample_df, sample_df.iloc[[0]]], ignore_index=True)
    assert len(clean(doubled)) == len(sample_df)


def test_clean_rejects_missing_columns(sample_df):
    with pytest.raises(ValueError, match="missing columns"):
        clean(sample_df.drop(columns=["value"]))


def test_load_snapshot_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="fetch_data"):
        load_snapshot(tmp_path / "nope.csv")


def test_real_snapshot_loads():
    """The committed snapshot should always be readable offline."""
    df = load_snapshot()
    assert not df.empty
    assert set(df["country"]) == {
        "Egypt",
        "Saudi Arabia",
        "Turkey",
        "Morocco",
        "Jordan",
    }
    assert df["year"].between(2000, 2024).all()
