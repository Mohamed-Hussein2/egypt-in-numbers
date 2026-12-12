import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture
def sample_df():
    """A tiny hand-made version of the snapshot, no network needed."""
    rows = [
        ("EGY", "Egypt", 2020, "NY.GDP.PCAP.CD", "GDP per capita", "current US$", 3600.0),
        ("EGY", "Egypt", 2024, "NY.GDP.PCAP.CD", "GDP per capita", "current US$", 3200.0),
        ("SAU", "Saudi Arabia", 2024, "NY.GDP.PCAP.CD", "GDP per capita", "current US$", 32000.0),
        ("JOR", "Jordan", 2023, "NY.GDP.PCAP.CD", "GDP per capita", "current US$", 4700.0),
        ("EGY", "Egypt", 2024, "SP.POP.TOTL", "Population", "people", 116_000_000),
    ]
    return pd.DataFrame(
        rows,
        columns=[
            "country_code",
            "country",
            "year",
            "indicator_code",
            "indicator",
            "unit",
            "value",
        ],
    )
