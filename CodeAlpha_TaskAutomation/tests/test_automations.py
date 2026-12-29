"""Unit tests for the automation tasks. No internet connection is needed."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import requests  # noqa: E402

from automations.extract_emails import extract_emails  # noqa: E402
from automations.move_jpg import move_jpgs  # noqa: E402
from automations.scrape_title import parse_title, scrape_title  # noqa: E402


class AutomationTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name)

    def test_move_dry_run_then_real_without_overwriting(self) -> None:
        source, target = self.tmp / "in", self.tmp / "out"
        source.mkdir()
        target.mkdir()
        (source / "a.jpg").write_text("new")
        (target / "a.jpg").write_text("old")

        move_jpgs(source, target, dry_run=True)
        self.assertTrue((source / "a.jpg").exists())

        result = move_jpgs(source, target)
        self.assertEqual(result.counts["moved"], 1)
        self.assertEqual((target / "a.jpg").read_text(), "old")
        self.assertEqual((target / "a_1.jpg").read_text(), "new")

    def test_missing_source_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            move_jpgs(self.tmp / "nope", self.tmp / "out")

    def test_emails_from_sample(self) -> None:
        output = self.tmp / "emails.txt"
        result = extract_emails(ROOT / "sample_data" / "contacts.txt", output)
        self.assertEqual((result.counts["unique"], result.counts["duplicates"]), (3, 1))
        self.assertEqual(output.read_text().split(), [
            "ama.mensah@example.com", "ama.m@example.org", "kojo+work@example.edu.gh"])

    def test_parse_title(self) -> None:
        self.assertEqual(parse_title("<title>\n A &amp; B </title>"), "A & B")
        self.assertIsNone(parse_title("<h1>No title</h1>"))

    def test_network_error_is_handled(self) -> None:
        with mock.patch("requests.get", side_effect=requests.ConnectionError), \
                self.assertLogs("automation", "ERROR"):
            result = scrape_title("https://example.com", self.tmp / "t.txt")
        self.assertFalse(result.ok)
        self.assertFalse((self.tmp / "t.txt").exists())


if __name__ == "__main__":
    unittest.main()
