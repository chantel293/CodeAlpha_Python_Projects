"""Extract unique email addresses from a text file."""

from __future__ import annotations

import logging
import re
from pathlib import Path

from .result import TaskResult

log = logging.getLogger("automation")

# Practical pattern for common addresses; not a full RFC 5322 validator.
EMAIL_RE = re.compile(
    r"(?<![\w.+-])[A-Za-z0-9_%+-]+(?:\.[A-Za-z0-9_%+-]+)*"
    r"@(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z]{2,}(?![\w-])"
)


def find_emails(text: str) -> list[str]:
    """Return every address found in text, in order, including repeats."""
    return EMAIL_RE.findall(text)


def extract_emails(source: Path, output: Path, dry_run: bool = False) -> TaskResult:
    """Save the unique addresses in source to output, one per line.

    Duplicates are matched ignoring case. Raises FileNotFoundError, ValueError
    or OSError when the files cannot be used.
    """
    if not source.is_file():
        raise FileNotFoundError(f"Input file not found: {source}")
    if source.resolve() == output.resolve():
        raise ValueError("Output must not overwrite the input file.")

    text = source.read_text(encoding="utf-8-sig", errors="replace")
    matches = find_emails(text)
    unique: dict[str, str] = {}
    for address in matches:
        unique.setdefault(address.lower(), address)

    result = TaskResult(dry_run)
    result.count("matches", len(matches))
    result.count("unique", len(unique))
    result.count("duplicates", len(matches) - len(unique))

    if not unique:
        log.warning("No email addresses found; no file written.")
    elif dry_run:
        for address in unique.values():
            log.info("Would save %s", address)
    else:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text("\n".join(unique.values()) + "\n", encoding="utf-8")
        log.info("Saved %d addresses to %s", len(unique), output)
    return result
