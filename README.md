# Naira Tracker

A self-updating archive of daily Naira (NGN) exchange rates against USD, GBP, EUR, CAD, CNY, GHS and ZAR, with a live chart page.

Every morning a GitHub Action fetches the latest rates, appends them to [`data/rates.csv`](data/rates.csv) and commits the change. The git history doubles as the dataset: every commit is one day of rates.

**Live page:** `https://<your-username>.github.io/naira-tracker/`

## What it does

- Collects daily NGN rates from free, keyless sources, with automatic fallback if one is down
- Stores a clean CSV anyone can download or load into Excel, Python or Sheets
- Serves a chart page with 1M to all-time ranges, per-currency trends, a converter and high/low stats
- Runs on GitHub Actions and GitHub Pages, so it costs nothing and needs no server

## How it works

```
GitHub Actions (daily, 08:23 Lagos time)
  -> scripts/fetch_rates.py     fetch rates, try sources in order
  -> data/rates.csv             one row per day, deduplicated by date
  -> data/latest.json           most recent row, for quick lookups
  -> git commit + push
GitHub Pages
  -> index.html                 reads the CSV and draws the charts
```

Rates are quoted as **Naira per 1 unit** of each currency. They are mid-market reference rates, not bank or parallel-market (BDC) quotes.

**Sources:** [ExchangeRate-API open access](https://www.exchangerate-api.com/docs/free) and [fawazahmed0/currency-api](https://github.com/fawazahmed0/exchange-api).

## Run it locally

```bash
python scripts/fetch_rates.py       # add today's rates
python scripts/backfill.py 365      # fill in the past year
python -m http.server               # then open http://localhost:8000
```

No dependencies beyond the Python standard library.

## Data format

| column | meaning |
|---|---|
| `date` | date the rate applies to (YYYY-MM-DD) |
| `usd`, `gbp`, `eur`, `cad`, `cny`, `ghs`, `zar` | Naira per 1 unit of that currency |
| `source` | which API the row came from |

## Roadmap

- [ ] Add a parallel-market rate column once a reliable public source is found
- [ ] Weekly summary in the README (biggest move, 7-day change)
- [ ] Simple JSON API: `data/<year>.json` per year
- [ ] Alerts when the rate moves more than 2% in a day
