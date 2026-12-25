# Egypt in Numbers

A small dashboard that puts Egypt next to Saudi Arabia, Turkey, Morocco
and Jordan, using World Bank data from 2000 to 2024.

I built this because I kept seeing single numbers about Egypt quoted
without context. A GDP-per-capita figure means a lot more when you can
see the countries around us on the same chart, and when you can see
that the same number looked very different ten years ago.

## What I found in the data

A few things that stood out to me while building this (all from the
snapshot in `data/`, fetched 12 December 2026):

- **Egypt's GDP per capita in dollars is mostly an exchange-rate
  story.** It peaked at $4,233 in 2022, then fell to $3,338 by 2024 —
  about 21% down in two years — even though real GDP still grew 3.8%
  in 2023 and 2.4% in 2024. The same pattern shows in 2017, when it
  dropped from $3,271 to $2,395 in one year. Comparing dollar GDP per
  capita across years without mentioning the currency is misleading,
  and this project made that very concrete for me.
- **Inflation is where Egypt really separates from its neighbours.**
  Egypt hit 33.9% in 2023 and 28.3% in 2024. In the same two years
  Jordan was at 2.1% and 1.6%, Saudi Arabia at 2.5% and 1.5%, and
  Morocco at 6.1% and 1.0%. Only Turkey was higher, at 53.9% and
  58.5%.
- **Internet access grew fast, but Egypt is still last in this
  group.** 0.6% of Egyptians were online in 2000 and 74.6% in 2024.
  That is a huge change in one generation, but Jordan (95.6%),
  Morocco (91.2%), Turkey (87.3%) and Saudi Arabia (100%) are all
  ahead.
- **Population pressure is real.** Egypt went from 73.1 million
  people in 2000 to 116.5 million in 2024, roughly 59% more people
  in 24 years. Turkey, the second largest here, grew from 65.4 to
  85.5 million over the same period.
- **Unemployment is not Egypt's worst number.** At 6.8% in 2024 it
  sits below Jordan (16.7%), Morocco (9.1%) and Turkey (8.8%). I
  would read that carefully though: this is the ILO modelled
  estimate, and it says nothing about informal work or job quality.
- **Life expectancy is quietly improving.** Egypt went from 67.3
  years in 2000 to 71.8 in 2024, still the lowest of the five
  countries (Saudi Arabia is at 79.0).

## The dashboard

Four tabs:

- **Overview** — Egypt's headline numbers, plus GDP per capita for
  all five countries.
- **Economy** — GDP growth, inflation and unemployment over time.
- **People & society** — population, internet users, life
  expectancy, and a "how much has Egypt changed?" calculator for the
  selected years.
- **Compare** — pick an indicator and a year and see the countries
  ranked, with the table behind the chart.

The sidebar filters countries and years. Headline numbers always use
each country's latest available year, and the year is shown, because
countries do not all report on the same schedule. The latest-value
tables under the charts follow the country filter, but not the year
slider, for the same reason.

## Running it

```bash
pip install -r requirements.txt
streamlit run app.py
```

The app reads `data/world_bank_snapshot.csv`, so it works offline.
To refresh the data from the World Bank API:

```bash
python scripts/fetch_data.py
```

The fetch script only uses the Python standard library. The API can
be slow, so it retries a few times; a full refresh takes a couple of
minutes.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover the cleaning step and the analysis helpers, using a
small hand-made fixture plus a check that the committed snapshot
loads. They do not need a network connection.

## Project structure

```
app.py                  Streamlit dashboard (4 tabs)
scripts/fetch_data.py   Downloads a fresh snapshot from the World Bank API
src/indicators.py       Countries and indicators used everywhere
src/data.py             Loading and cleaning the snapshot
src/analysis.py         Filtering, ranking, change calculations, formatting
data/                   Cached snapshot CSV + fetch metadata
tests/                  pytest tests
```

## Data and limitations

- Source: [World Bank API](https://api.worldbank.org/v2), indicators
  `NY.GDP.PCAP.CD`, `NY.GDP.MKTP.KD.ZG`, `FP.CPI.TOTL.ZG`,
  `SL.UEM.TOTL.ZS`, `SP.POP.TOTL`, `IT.NET.USER.ZS` and
  `SP.DYN.LE00.IN`, for Egypt, Saudi Arabia, Turkey, Morocco and
  Jordan, 2000–2024. The snapshot in this repo was fetched on
  12 December 2026 (875 rows, no missing values in this range).
- GDP per capita is in **current US dollars**, so it moves with the
  exchange rate as much as with the real economy. I kept it because
  it is the figure people quote, but the GDP growth chart is the
  better guide to how the economy itself performed.
- Unemployment is the ILO modelled estimate. It is comparable
  across countries, but it does not capture informal employment.
- Five countries and seven indicators is a starting point, not a
  full picture. Adding education and health spending is the obvious
  next step, but those series have more gaps.

## Author

Mohamed Hussein — computer science graduate (cybersecurity track),
building data-analysis and security projects. Feedback welcome.
