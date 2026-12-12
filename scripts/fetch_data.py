"""Download the World Bank data used by the dashboard.

Run this when you want a fresh snapshot:

    python scripts/fetch_data.py

It writes data/world_bank_snapshot.csv (one row per country, year and
indicator) plus a small metadata file with the fetch date. The app
reads the CSV, so it also works offline with the committed snapshot.

Only the standard library is used here on purpose: refreshing the data
should not depend on the dashboard's packages being installed.
"""

import csv
import json
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.indicators import COUNTRIES, END_YEAR, INDICATORS, START_YEAR

API = "https://api.worldbank.org/v2"
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def fetch_indicator(code):
    """Return the raw records for one indicator, all countries/years."""
    countries = ";".join(COUNTRIES)
    url = (
        f"{API}/country/{countries}/indicator/{code}"
        f"?format=json&per_page=2000&date={START_YEAR}:{END_YEAR}"
    )
    # The API is usually fine, but it does time out now and then.
    for attempt in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                payload = json.load(response)
            break
        except Exception:
            if attempt == 4:
                raise
            time.sleep(5 * (attempt + 1))

    # payload is [page_info, records]; records can be None if empty.
    return payload[1] or []


def main():
    rows = []
    for code, (label, unit, _fmt) in INDICATORS.items():
        records = fetch_indicator(code)
        kept = 0
        for record in records:
            if record["value"] is None:
                continue  # the Bank leaves gaps; we just skip them
            rows.append(
                {
                    "country_code": record["countryiso3code"],
                    "country": COUNTRIES[record["countryiso3code"]],
                    "year": int(record["date"]),
                    "indicator_code": code,
                    "indicator": label,
                    "unit": unit,
                    "value": record["value"],
                }
            )
            kept += 1
        print(f"{label}: {kept} values")

    rows.sort(key=lambda r: (r["indicator"], r["country"], r["year"]))

    DATA_DIR.mkdir(exist_ok=True)
    snapshot = DATA_DIR / "world_bank_snapshot.csv"
    with snapshot.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    metadata = {
        "source": "World Bank API (api.worldbank.org)",
        "fetched_on": date.today().isoformat(),
        "countries": COUNTRIES,
        "indicators": {code: label for code, (label, _u, _f) in INDICATORS.items()},
        "years": [START_YEAR, END_YEAR],
        "rows": len(rows),
    }
    (DATA_DIR / "snapshot_metadata.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(rows)} rows to {snapshot}")


if __name__ == "__main__":
    main()
