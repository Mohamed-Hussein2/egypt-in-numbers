"""Loading and tidying the cached World Bank snapshot."""

from pathlib import Path

import pandas as pd

SNAPSHOT = Path(__file__).resolve().parents[1] / "data" / "world_bank_snapshot.csv"

EXPECTED_COLUMNS = [
    "country_code",
    "country",
    "year",
    "indicator_code",
    "indicator",
    "unit",
    "value",
]


def load_snapshot(path=SNAPSHOT):
    """Read the snapshot CSV into a clean DataFrame.

    Raises FileNotFoundError with a hint if the snapshot is missing,
    since the fix is just to run the fetch script.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"No data snapshot at {path}. Run: python scripts/fetch_data.py"
        )
    df = pd.read_csv(path)
    return clean(df)


def clean(df):
    """Normalise types and drop rows we cannot use.

    The World Bank sometimes returns a year with no value; the fetch
    script already skips those, but I clean again here so the app is
    safe if someone edits the CSV by hand.
    """
    missing = [c for c in EXPECTED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Snapshot is missing columns: {missing}")

    df = df[EXPECTED_COLUMNS].copy()
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["year", "value"])
    df["year"] = df["year"].astype(int)
    df["country"] = df["country"].str.strip()
    df["indicator"] = df["indicator"].str.strip()
    df = df.drop_duplicates(subset=["country_code", "year", "indicator_code"])
    return df.sort_values(["indicator", "country", "year"]).reset_index(drop=True)
