"""Unit tests for the Stock Portfolio Tracker."""

import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from portfolio import Portfolio, allocate_percentages, parse_quantity  # noqa: E402
from reporting import export, load_entries  # noqa: E402


class PortfolioTests(unittest.TestCase):
    def test_multiple_entries_are_combined(self) -> None:
        portfolio = Portfolio()
        portfolio.add("aapl", "10")
        portfolio.add("AAPL", "5")
        position = portfolio.positions()[0]
        self.assertEqual((position.entries, position.value), (2, Decimal("2700")))

    def test_invalid_quantities_rejected(self) -> None:
        for bad in ["", "abc", "0", "-2", "nan", "inf", "1e20", "0.0000001"]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_quantity(bad)

    def test_allocation_adds_to_exactly_100(self) -> None:
        self.assertEqual(sum(allocate_percentages([Decimal(1)] * 3)), Decimal("100.0"))

    def test_sample_file_and_exports(self) -> None:
        portfolio = Portfolio()
        warnings = load_entries(ROOT / "sample_data" / "holdings.csv", portfolio)
        self.assertEqual(len(warnings), 2)
        self.assertEqual(portfolio.total_value, Decimal("5845.0"))
        with tempfile.TemporaryDirectory() as folder:
            for fmt in ("csv", "txt"):
                self.assertTrue(export(portfolio, fmt, Path(folder)).exists())


if __name__ == "__main__":
    unittest.main()
