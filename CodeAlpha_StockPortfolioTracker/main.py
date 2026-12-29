"""Command-line entry point for the Stock Portfolio Tracker."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from portfolio import Portfolio, parse_quantity, parse_ticker
from reporting import export, load_entries, money, summary_table


def prompt_entries(portfolio: Portfolio) -> None:
    """Ask for stock names and quantities until the user types 'done'."""
    print("Available stocks (demo prices):")
    for ticker, price in portfolio.prices.items():
        print(f"  {ticker:<6} {money(price)}")
    while True:
        name = input("\nStock ticker (or 'done'): ").strip()
        if name.lower() == "done":
            return
        try:
            ticker = parse_ticker(name, portfolio.prices)
            while True:
                text = input(f"Quantity of {ticker}: ")
                try:
                    parse_quantity(text)
                    break
                except ValueError as error:
                    print(f"  {error}")
            portfolio.add(ticker, text)
            print(f"  Added {text.strip()} x {ticker}")
        except ValueError as error:
            print(f"  {error}")


def main(argv: list[str] | None = None) -> int:
    """Run the tracker and return an exit code."""
    parser = argparse.ArgumentParser(description="Stock Portfolio Tracker")
    parser.add_argument("--input", type=Path, help="CSV file of ticker,quantity rows")
    parser.add_argument("--export", choices=["csv", "txt"], help="save a report")
    parser.add_argument("--out", type=Path, default=Path("exports"), help="report folder")
    args = parser.parse_args(argv)

    portfolio = Portfolio()
    try:
        if args.input:
            for warning in load_entries(args.input, portfolio):
                print(warning, file=sys.stderr)
        else:
            prompt_entries(portfolio)
    except (KeyboardInterrupt, EOFError):
        print("\nInput ended.")
    except (OSError, ValueError) as error:
        print(f"Could not read {args.input}: {error}", file=sys.stderr)
        return 1

    if not portfolio:
        print("No valid entries, nothing to report.")
        return 1
    print(f"\n{summary_table(portfolio)}")

    if args.export:
        try:
            print(f"Saved: {export(portfolio, args.export, args.out)}")
        except OSError as error:
            print(f"Export failed: {error}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
