"""One-off: fill data/rates.csv with past daily rates so the chart has history on day one.

Usage: python scripts/backfill.py [days]   (default 365)

Uses the dated snapshots of fawazahmed0/currency-api, which go back to March 2024.
Existing dates are kept as they are.
"""

import datetime as dt
import sys
import time

from common import get_json, naira_per_unit, read_rows, write_rows

URLS = [
    "https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@{d}/v1/currencies/usd.json",
    "https://{d}.currency-api.pages.dev/v1/currencies/usd.json",
]


def fetch_day(day):
    for url in URLS:
        try:
            d = get_json(url.format(d=day))
            return naira_per_unit(d["usd"])
        except Exception:
            continue
    return None


def main():
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 365
    rows = read_rows()
    have = {r["date"] for r in rows}
    today = dt.date.today()
    added = 0
    for i in range(days, 0, -1):
        day = (today - dt.timedelta(days=i)).isoformat()
        if day in have:
            continue
        rates = fetch_day(day)
        if rates and "usd" in rates:
            rows.append({"date": day, **rates, "source": "fawazahmed0/currency-api"})
            added += 1
        time.sleep(0.15)
    write_rows(rows)
    print(f"Backfilled {added} days.")


if __name__ == "__main__":
    main()
