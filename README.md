# jrba-ds-412623105003

Data science project for Nesavu Handlooms: order cleaning with SQL analysis, an A/B test of the new checkout, a weekly orders forecast and tested statistics helpers.

## How to run

1. Create a virtual environment: `python -m venv .venv`
2. Activate it (Windows): `.venv\Scripts\activate`
3. Install the packages: `pip install -r requirements.txt`
4. Run the commands below from the top folder.

| Command | What it does |
|---|---|
| `python analysis.py` | Cleans the orders, prints 6 summary lines, saves a clean CSV and 2 charts in `out/` |
| `python abtest.py` | Runs the checkout A/B test and prints the results by device |
| `python forecast.py` | Forecasts weekly orders, compares with a baseline and saves a chart |

## Tests

Run `python -m pytest`.
