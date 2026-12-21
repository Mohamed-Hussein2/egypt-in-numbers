from src.analysis import (
    change_over_period,
    describe_change,
    filter_data,
    format_value,
    latest_values,
    pivot_for_chart,
    rank_in_year,
)


def test_filter_by_country_and_years(sample_df):
    out = filter_data(sample_df, countries=["Egypt"], year_range=(2021, 2024))
    assert set(out["country"]) == {"Egypt"}
    assert out["year"].min() >= 2021


def test_latest_values_uses_each_countrys_own_latest_year(sample_df):
    latest = latest_values(sample_df, "GDP per capita")
    by_country = latest.set_index("country")
    # Jordan only reports up to 2023 in the fixture; it should still
    # appear, with 2023 shown as its year.
    assert by_country.loc["Jordan", "year"] == 2023
    assert by_country.loc["Egypt", "value"] == 3200.0
    # Sorted highest first.
    assert latest.iloc[0]["country"] == "Saudi Arabia"


def test_change_over_period(sample_df):
    result = change_over_period(sample_df, "Egypt", "GDP per capita", 2020, 2024)
    assert result["change"] == -400.0
    assert round(result["pct"], 1) == -11.1


def test_change_over_period_missing_year(sample_df):
    assert change_over_period(sample_df, "Egypt", "GDP per capita", 2019, 2024) is None


def test_rank_in_year(sample_df):
    ranked = rank_in_year(sample_df, "GDP per capita", 2024)
    assert list(ranked["country"]) == ["Saudi Arabia", "Egypt"]
    assert list(ranked["rank"]) == [1, 2]


def test_pivot_for_chart(sample_df):
    table = pivot_for_chart(sample_df, "GDP per capita")
    assert table.loc[2024, "Egypt"] == 3200.0
    assert table.index.name == "year"


def test_format_value():
    assert format_value(3200.4, "money") == "$3,200"
    assert format_value(7.25, "percent") == "7.2%"
    assert format_value(116_000_000, "population") == "116.0M"
    assert format_value(71.53, "years") == "71.5 years"
    assert format_value(None, "money") == "—"


def test_describe_change_percent_indicator_uses_points():
    result = {"start": 8.0, "end": 28.0, "pct": 250.0}
    assert describe_change(result, "percent") == "+20.0 percentage points"


def test_describe_change_life_expectancy_uses_years():
    result = {"start": 68.0, "end": 71.5, "pct": 5.1}
    assert describe_change(result, "years") == "+3.5 years"


def test_describe_change_level_indicator_uses_percent():
    result = {"start": 100.0, "end": 150.0, "pct": 50.0}
    assert describe_change(result, "money") == "+50.0%"


def test_describe_change_missing_pct_is_empty():
    result = {"start": 0.0, "end": 5.0, "pct": None}
    assert describe_change(result, "money") == ""
    assert describe_change(None, "percent") == ""
