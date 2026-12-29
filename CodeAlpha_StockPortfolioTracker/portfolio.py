"""Core portfolio logic: prices, validation and calculations (no input/output)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_DOWN, Decimal, InvalidOperation
from typing import Mapping

# Hardcoded demo prices in USD (not live market data).
STOCK_PRICES: dict[str, Decimal] = {
    "AAPL": Decimal("180"),
    "TSLA": Decimal("250"),
    "GOOGL": Decimal("140"),
    "MSFT": Decimal("410"),
    "AMZN": Decimal("175"),
}

MAX_QUANTITY = Decimal("1000000000")


@dataclass(frozen=True)
class Position:
    """All entries for one ticker, combined."""

    ticker: str
    entries: int
    quantity: Decimal
    price: Decimal
    value: Decimal
    allocation: Decimal  # percentage of the portfolio, one decimal place


def parse_ticker(text: str, prices: Mapping[str, Decimal] = STOCK_PRICES) -> str:
    """Return the normalised ticker, or raise ValueError if it is unknown."""
    ticker = text.strip().upper()
    if ticker not in prices:
        known = ", ".join(sorted(prices))
        raise ValueError(f"Unknown ticker '{text.strip()}'. Choose from: {known}")
    return ticker


def parse_quantity(text: str) -> Decimal:
    """Return a positive share quantity (fractions allowed), or raise ValueError."""
    try:
        quantity = Decimal(text.strip())
    except InvalidOperation:
        raise ValueError(f"'{text.strip()}' is not a number.") from None
    if not quantity.is_finite() or quantity <= 0 or quantity > MAX_QUANTITY:
        raise ValueError(f"Quantity must be above 0 and at most {MAX_QUANTITY:,}.")
    if quantity.as_tuple().exponent < -6:
        raise ValueError("Use at most 6 decimal places.")
    return quantity


def allocate_percentages(values: list[Decimal]) -> list[Decimal]:
    """Split 100.0% across values so the rounded figures add up to exactly 100.0.

    Uses the largest-remainder method: round every share down, then hand the
    leftover tenths to the shares that lost the most.
    """
    total = sum(values, Decimal(0))
    if total <= 0:
        return [Decimal("0.0") for _ in values]
    raw = [value * 100 / total for value in values]
    step = Decimal("0.1")
    rounded = [share.quantize(step, rounding=ROUND_DOWN) for share in raw]
    leftover = int((Decimal("100.0") - sum(rounded)) / step)
    by_remainder = sorted(range(len(raw)), key=lambda i: raw[i] - rounded[i], reverse=True)
    for index in by_remainder[:leftover]:
        rounded[index] += step
    return rounded


class Portfolio:
    """A collection of purchase entries; a ticker may be added many times."""

    def __init__(self, prices: Mapping[str, Decimal] = STOCK_PRICES) -> None:
        self.prices = dict(prices)
        self._entries: list[tuple[str, Decimal]] = []

    def add(self, ticker: str, quantity: str) -> None:
        """Validate and record one entry."""
        self._entries.append((parse_ticker(ticker, self.prices), parse_quantity(quantity)))

    def __len__(self) -> int:
        return len(self._entries)

    @property
    def total_value(self) -> Decimal:
        """Total investment value across all entries."""
        return sum((self.prices[t] * q for t, q in self._entries), Decimal(0))

    def positions(self) -> list[Position]:
        """Return one Position per ticker, largest value first."""
        grouped: dict[str, list[Decimal]] = {}
        for ticker, quantity in self._entries:
            grouped.setdefault(ticker, []).append(quantity)
        rows = [
            (ticker, len(items), sum(items, Decimal(0)), self.prices[ticker])
            for ticker, items in grouped.items()
        ]
        rows.sort(key=lambda row: (-row[2] * row[3], row[0]))
        shares = allocate_percentages([row[2] * row[3] for row in rows])
        return [
            Position(ticker, count, quantity, price, quantity * price, share)
            for (ticker, count, quantity, price), share in zip(rows, shares)
        ]
