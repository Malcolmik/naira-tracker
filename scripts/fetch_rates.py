"""Fetch today's Naira rates and add them to data/rates.csv.

Tries several free, keyless sources in order and uses the first that works.
Exits non-zero only if every source fails, so a bad day shows up as a failed run.
"""

import datetime as dt
import sys

from common import get_json, naira_per_unit, read_rows, write_rows


def from_er_api():
    d = get_json("https://open.er-api.com/v6/latest/USD")
    if d.get("result") != "success":
        raise ValueError(f"bad result: {d.get('result')}")
    date = dt.datetime.fromtimestamp(d["time_last_update_unix"], dt.timezone.utc).date()
    return date.isoformat(), naira_per_unit(d["rates"]), "open.er-api.com"


def from_currency_api(base_url):
    d = get_json(base_url)
    return d["date"], naira_per_unit(d["usd"]), "fawazahmed0/currency-api"


SOURCES = [
    from_er_api,
    lambda: from_currency_api("https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/usd.json"),
    lambda: from_currency_api("https://latest.currency-api.pages.dev/v1/currencies/usd.json"),
]


def main():
    errors = []
    for fetch in SOURCES:
        try:
            date, rates, source = fetch()
            if not rates or "usd" not in rates:
                raise ValueError("NGN missing from response")
            break
        except Exception as e:  # try the next source
            errors.append(f"{getattr(fetch, '__name__', 'source')}: {e}")
    else:
        print("All sources failed:\n  " + "\n  ".join(errors), file=sys.stderr)
        sys.exit(1)

    rows = read_rows()
    if any(r["date"] == date for r in rows):
        print(f"{date} already recorded, nothing to do.")
        return

    rows.append({"date": date, **rates, "source": source})
    write_rows(rows)
    print(f"Added {date}: 1 USD = {rates['usd']:,.2f} NGN ({source})")


if __name__ == "__main__":
    main()
