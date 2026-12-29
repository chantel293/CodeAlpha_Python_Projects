"""Formatting, file loading and timestamped CSV/TXT export."""

from __future__ import annotations

import csv
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

from portfolio import Portfolio


def money(amount: Decimal) -> str:
    """Format an amount as US dollars, e.g. $1,234.50."""
    return f"${amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"


def shares(quantity: Decimal) -> str:
    """Format a quantity without trailing zeros."""
    text = f"{quantity:,f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def summary_table(portfolio: Portfolio) -> str:
    """Return the summary as an aligned text table."""
    header = ("Ticker", "Entries", "Shares", "Price", "Value", "Alloc.")
    rows = [
        (p.ticker, str(p.entries), shares(p.quantity), money(p.price),
         money(p.value), f"{p.allocation}%")
        for p in portfolio.positions()
    ]
    widths = [max(len(row[i]) for row in [header, *rows]) for i in range(len(header))]

    def line(row: tuple[str, ...]) -> str:
        cells = [row[0].ljust(widths[0])]
        cells += [cell.rjust(width) for cell, width in zip(row[1:], widths[1:])]
        return "  ".join(cells)

    rule = "-" * len(line(header))
    return "\n".join(
        [line(header), rule, *map(line, rows), rule,
         f"TOTAL INVESTMENT: {money(portfolio.total_value)}"]
    )


def load_entries(path: Path, portfolio: Portfolio) -> list[str]:
    """Add entries from a CSV with 'ticker,quantity' columns.

    Bad rows are skipped and described in the returned list of warnings.
    Raises OSError if the file cannot be read and ValueError if it is not a
    valid CSV with the expected header.
    """
    warnings: list[str] = []
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not {"ticker", "quantity"} <= set(reader.fieldnames or []):
            raise ValueError("CSV needs a header row: ticker,quantity")
        for row in reader:
            try:
                portfolio.add(row["ticker"] or "", row["quantity"] or "")
            except ValueError as error:
                warnings.append(f"Line {reader.line_num} skipped: {error}")
    return warnings


def export(portfolio: Portfolio, fmt: str, folder: Path,
           now: datetime | None = None) -> Path:
    """Write a 'csv' or 'txt' report with a timestamp in its name and content."""
    if fmt not in ("csv", "txt"):
        raise ValueError("Format must be 'csv' or 'txt'.")
    now = now or datetime.now().astimezone()
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"portfolio_{now:%Y%m%d_%H%M%S_%f}.{fmt}"
    stamp = now.isoformat(timespec="seconds")
    with path.open("x", newline="", encoding="utf-8") as handle:
        if fmt == "txt":
            handle.write(f"Generated: {stamp}\n\n{summary_table(portfolio)}\n")
        else:
            writer = csv.writer(handle)
            writer.writerow(["generated_at", "ticker", "entries", "shares",
                             "price_usd", "value_usd", "allocation_percent"])
            for p in portfolio.positions():
                writer.writerow([stamp, p.ticker, p.entries, shares(p.quantity).replace(",", ""),
                                 f"{p.price:.2f}", f"{p.value:.2f}", p.allocation])
    return path
