"""Shared result type so every task reports counts the same way."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class TaskResult:
    """Outcome of one automation run."""

    dry_run: bool = False
    counts: dict[str, int] = field(default_factory=dict)

    def count(self, name: str, amount: int = 1) -> None:
        """Increase a named counter."""
        self.counts[name] = self.counts.get(name, 0) + amount

    @property
    def ok(self) -> bool:
        """True when nothing failed."""
        return not self.counts.get("failed")

    def summary(self) -> str:
        """One-line summary for the log."""
        parts = ", ".join(f"{k}={v}" for k, v in self.counts.items()) or "nothing to do"
        prefix = "DRY RUN (no changes made) | " if self.dry_run else ""
        return f"{prefix}Summary: {parts}"
