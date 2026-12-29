# Stock Portfolio Tracker

CodeAlpha Python Programming internship, Task 2. Calculates total investment from
hardcoded stock prices. Python 3.9+, standard library only.

**Features:** multiple entries per ticker, allocation percentages, currency
formatting, summary table, input validation, timestamped CSV/TXT export.

## Run

Run these inside this folder (on Windows, use `py` if `python` is not found).

```bash
python main.py                                            # interactive
python main.py --input sample_data/holdings.csv           # sample data
python main.py --input sample_data/holdings.csv --export csv
python main.py --input sample_data/holdings.csv --export txt --out exports
python -m unittest discover -s tests                      # tests
```

The sample file contains two bad rows on purpose, to show that they are reported
and skipped. Prices are fixed demo values, not live market data.

## Design choices

- `Decimal` instead of `float`, so money arithmetic has no binary rounding errors.
- Largest-remainder rounding, so allocations always total exactly 100.0%.
- Logic (`portfolio.py`), presentation (`reporting.py`) and CLI (`main.py`) are
  separate, so the calculations can be tested without typing input.
