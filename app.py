"""Egypt in Numbers — a small World Bank dashboard.

Run with:  streamlit run app.py

Egypt is compared with Saudi Arabia, Turkey, Morocco and Jordan:
neighbours and regional peers that are interesting to put next to
each other. Data comes from the cached snapshot in data/, refreshed
by scripts/fetch_data.py.
"""

import plotly.express as px
import streamlit as st

from src.analysis import (
    change_over_period,
    describe_change,
    filter_data,
    format_value,
    latest_values,
    pivot_for_chart,
    rank_in_year,
)
from src.data import load_snapshot
from src.indicators import INDICATORS

st.set_page_config(page_title="Egypt in Numbers", layout="wide")

# One colour per country, Egypt highlighted, used in every chart.
COLOURS = {
    "Egypt": "#c0392b",
    "Saudi Arabia": "#1e8449",
    "Turkey": "#2471a3",
    "Morocco": "#b9770e",
    "Jordan": "#6c3483",
}

LABEL_TO_KIND = {label: kind for label, _unit, kind in INDICATORS.values()}
LABEL_TO_UNIT = {label: unit for label, unit, _kind in INDICATORS.values()}


@st.cache_data
def get_data():
    return load_snapshot()


def line_chart(df, indicator):
    """Line chart of one indicator over time, one line per country."""
    sub = df[df["indicator"] == indicator]
    fig = px.line(
        sub,
        x="year",
        y="value",
        color="country",
        color_discrete_map=COLOURS,
        markers=True,
        labels={"value": f"{indicator} ({LABEL_TO_UNIT[indicator]})", "year": ""},
    )
    fig.update_layout(legend_title_text="", margin=dict(t=10))
    return fig


def latest_table(df, indicator):
    """Latest value per country as a small formatted table."""
    latest = latest_values(df, indicator).copy()
    kind = LABEL_TO_KIND[indicator]
    latest["value"] = latest["value"].map(lambda v: format_value(v, kind))
    latest.columns = ["Country", "Latest year", indicator]
    return latest


def main():
    df = get_data()
    countries = sorted(df["country"].unique())
    min_year, max_year = int(df["year"].min()), int(df["year"].max())

    st.title("Egypt in Numbers")
    st.caption(
        "Egypt next to Saudi Arabia, Turkey, Morocco and Jordan, "
        f"{min_year}–{max_year}. Source: World Bank."
    )

    with st.sidebar:
        st.header("Filters")
        selected = st.multiselect("Countries", countries, default=countries)
        years = st.slider(
            "Years", min_year, max_year, (max(min_year, 2005), max_year)
        )
        st.caption(
            "The charts below follow these filters. The headline "
            "numbers always use each country's latest available year."
        )

    if not selected:
        st.warning("Pick at least one country in the sidebar.")
        return

    view = filter_data(df, countries=selected, year_range=years)
    # Latest-value tables follow the country filter but not the year
    # slider: they always show each selected country's latest year.
    by_country = filter_data(df, countries=selected)

    overview, economy, people, compare = st.tabs(
        ["Overview", "Economy", "People & society", "Compare"]
    )

    with overview:
        st.subheader("Egypt at a glance (latest available year)")
        cards = [
            "GDP per capita",
            "Population",
            "Inflation",
            "Unemployment",
            "Internet users",
        ]
        columns = st.columns(len(cards))
        for column, indicator in zip(columns, cards):
            latest = latest_values(df, indicator)
            egypt = latest[latest["country"] == "Egypt"]
            if egypt.empty:
                continue
            row = egypt.iloc[0]
            column.metric(
                indicator,
                format_value(row["value"], LABEL_TO_KIND[indicator]),
                help=f"Latest year available: {int(row['year'])}",
            )

        st.subheader("GDP per capita over time")
        st.plotly_chart(
            line_chart(view, "GDP per capita"), use_container_width=True
        )
        st.dataframe(
            latest_table(by_country, "GDP per capita"),
            hide_index=True,
            use_container_width=True,
        )

    with economy:
        for indicator in ["GDP growth", "Inflation", "Unemployment"]:
            st.subheader(indicator)
            st.plotly_chart(line_chart(view, indicator), use_container_width=True)
            st.dataframe(
                latest_table(by_country, indicator),
                hide_index=True,
                use_container_width=True,
            )

    with people:
        for indicator in ["Population", "Internet users", "Life expectancy"]:
            st.subheader(indicator)
            st.plotly_chart(line_chart(view, indicator), use_container_width=True)

        st.subheader("How much has Egypt changed?")
        change_indicator = st.selectbox(
            "Indicator", list(LABEL_TO_KIND), key="change_indicator"
        )
        start, end = years
        result = change_over_period(df, "Egypt", change_indicator, start, end)
        if result is None:
            st.info(
                f"Egypt has no {change_indicator} value for {start} or {end}, "
                "so I cannot calculate the change for exactly those years."
            )
        else:
            kind = LABEL_TO_KIND[change_indicator]
            change = describe_change(result, kind)
            suffix = f" ({change})" if change else ""
            st.write(
                f"Egypt's {change_indicator.lower()} went from "
                f"**{format_value(result['start'], kind)}** in {start} to "
                f"**{format_value(result['end'], kind)}** in {end}{suffix}."
            )

    with compare:
        st.subheader("Pick an indicator and a year")
        indicator = st.selectbox("Indicator", list(LABEL_TO_KIND))
        available_years = sorted(
            df[df["indicator"] == indicator]["year"].unique(), reverse=True
        )
        year = st.selectbox("Year", available_years)

        ranked = rank_in_year(
            filter_data(df, countries=selected), indicator, year
        )
        if ranked.empty:
            st.info("No data for that combination.")
        else:
            fig = px.bar(
                ranked,
                x="country",
                y="value",
                color="country",
                color_discrete_map=COLOURS,
                labels={
                    "value": f"{indicator} ({LABEL_TO_UNIT[indicator]})",
                    "country": "",
                },
            )
            fig.update_layout(showlegend=False, margin=dict(t=10))
            st.plotly_chart(fig, use_container_width=True)

            table = ranked.copy()
            table["value"] = table["value"].map(
                lambda v: format_value(v, LABEL_TO_KIND[indicator])
            )
            table.columns = ["Country", indicator, "Rank"]
            st.dataframe(table, hide_index=True, use_container_width=True)
            st.caption(
                "Rank 1 is simply the largest value. For unemployment "
                "and inflation, larger is not better."
            )

        st.subheader("The numbers behind the chart")
        st.dataframe(
            pivot_for_chart(view, indicator).round(2),
            use_container_width=True,
        )


if __name__ == "__main__":
    main()
