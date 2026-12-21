"""Small helpers the dashboard uses to slice and summarise the data.

Kept separate from app.py so they can be unit-tested without
Streamlit.
"""

import pandas as pd


def filter_data(df, countries=None, indicator=None, year_range=None):
    """Filter by country names, one indicator label and/or a year range."""
    out = df
    if countries:
        out = out[out["country"].isin(countries)]
    if indicator:
        out = out[out["indicator"] == indicator]
    if year_range:
        start, end = year_range
        out = out[(out["year"] >= start) & (out["year"] <= end)]
    return out


def latest_values(df, indicator):
    """Most recent value per country for one indicator.

    Countries do not always report in the same final year, so this
    takes each country's own latest row and keeps the year visible
    instead of pretending everything is from the same year.
    """
    sub = df[df["indicator"] == indicator].sort_values("year")
    latest = sub.groupby("country", as_index=False).tail(1)
    return latest[["country", "year", "value"]].sort_values(
        "value", ascending=False
    ).reset_index(drop=True)


def pivot_for_chart(df, indicator):
    """Year x country table, the shape line charts like."""
    sub = df[df["indicator"] == indicator]
    return sub.pivot_table(index="year", columns="country", values="value")


def change_over_period(df, country, indicator, start_year, end_year):
    """Absolute and percentage change between two years, or None.

    Returns None when either endpoint is missing rather than guessing
    with a nearby year.
    """
    sub = df[(df["country"] == country) & (df["indicator"] == indicator)]
    by_year = sub.set_index("year")["value"]
    if start_year not in by_year or end_year not in by_year:
        return None
    start, end = by_year[start_year], by_year[end_year]
    if start == 0:
        return {"start": start, "end": end, "change": end - start, "pct": None}
    return {
        "start": start,
        "end": end,
        "change": end - start,
        "pct": (end - start) / abs(start) * 100,
    }


def describe_change(result, kind):
    """Short text for a change result.

    Percent indicators (inflation, unemployment, internet users)
    change in percentage points, not percent: going from 8% to 28%
    is +20 percentage points, and calling it +250% misleads. Life
    expectancy changes in years for the same reason: gaining 3.5
    years says more than +5.0%.
    """
    if result is None:
        return ""
    if kind == "percent":
        return f"{result['end'] - result['start']:+.1f} percentage points"
    if kind == "years":
        return f"{result['end'] - result['start']:+.1f} years"
    if result["pct"] is None:
        return ""
    return f"{result['pct']:+.1f}%"


def rank_in_year(df, indicator, year):
    """Countries ranked for one indicator in one year, best value first.

    "Best" here just means the largest value; whether larger is
    actually better depends on the indicator (it is not, for
    unemployment or inflation).
    """
    sub = df[(df["indicator"] == indicator) & (df["year"] == year)]
    ranked = sub[["country", "value"]].sort_values("value", ascending=False)
    ranked = ranked.reset_index(drop=True)
    ranked["rank"] = range(1, len(ranked) + 1)
    return ranked


def format_value(value, kind):
    """Format a number the way it should appear in the dashboard."""
    if value is None or pd.isna(value):
        return "—"
    if kind == "money":
        return f"${value:,.0f}"
    if kind == "percent":
        return f"{value:.1f}%"
    if kind == "population":
        if value >= 1_000_000:
            return f"{value / 1_000_000:.1f}M"
        return f"{value:,.0f}"
    if kind == "years":
        return f"{value:.1f} years"
    return f"{value:,.2f}"
