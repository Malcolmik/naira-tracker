"""Shared helpers for fetching Naira exchange rates and writing them to CSV."""

import csv
import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "data", "rates.csv")
LATEST_PATH = os.path.join(ROOT, "data", "latest.json")

# Currencies tracked, quoted as "how many Naira for 1 unit".
CURRENCIES = ["USD", "GBP", "EUR", "CAD", "CNY", "GHS", "ZAR"]
FIELDS = ["date"] + [c.lower() for c in CURRENCIES] + ["source"]

UA = {"User-Agent": "naira-tracker (github.com)"}


def get_json(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def naira_per_unit(usd_based_rates):
    """Turn a {CURRENCY: units per 1 USD} table into {currency: NGN per 1 unit}.

    Keys may be upper or lower case. Returns None if NGN is missing.
    """
    rates = {k.upper(): float(v) for k, v in usd_based_rates.items() if v}
    ngn = rates.get("NGN")
    if not ngn:
        return None
    out = {}
    for c in CURRENCIES:
        if c == "USD":
            out["usd"] = round(ngn, 4)
        elif rates.get(c):
            out[c.lower()] = round(ngn / rates[c], 4)
    return out


def read_rows():
    if not os.path.exists(CSV_PATH):
        return []
    with open(CSV_PATH, newline="") as f:
        return list(csv.DictReader(f))


def write_rows(rows):
    rows = sorted({r["date"]: r for r in rows}.values(), key=lambda r: r["date"])
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)
    with open(CSV_PATH, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})
    if rows:
        with open(LATEST_PATH, "w") as f:
            json.dump(rows[-1], f, indent=2)
            f.write("\n")
    return rows
