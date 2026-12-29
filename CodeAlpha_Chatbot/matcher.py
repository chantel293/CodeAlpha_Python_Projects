"""Rule-based intent matching with a confidence score between 0 and 1."""

from __future__ import annotations

import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Sequence

from intents import INTENTS, Intent

CONFIDENT = 0.75   # answer directly at or above this score
UNSURE_FROM = 0.60  # between the two, ask "did you mean ...?"


@dataclass(frozen=True)
class Match:
    """Best intent found for a message."""

    intent: Intent | None
    confidence: float
    pattern: str = ""


def normalise(text: str) -> list[str]:
    """Lowercase, drop apostrophes and punctuation, and split into words."""
    return re.findall(r"[a-z0-9]+", re.sub(r"['’]", "", text.lower()))


def score(words: list[str], pattern: list[str]) -> float:
    """Score how well one pattern explains a message.

    A whole-phrase hit scores 0.75 to 1.0, higher when the phrase covers more of
    the message. Otherwise spelling similarity is used, which catches typos.
    """
    size = len(pattern)
    if any(words[i:i + size] == pattern for i in range(len(words) - size + 1)):
        return 0.75 + 0.25 * size / len(words)
    if len(" ".join(pattern)) < 4:  # too short for safe typo matching ("by" != "bye")
        return 0.0
    return SequenceMatcher(None, " ".join(words), " ".join(pattern)).ratio()


def match(message: str, intents: Sequence[Intent] = INTENTS) -> Match:
    """Return the highest-scoring intent, or Match(None, ...) if too weak."""
    words = normalise(message)
    best = Match(None, 0.0)
    if not words:
        return best
    for intent in intents:
        for pattern in intent.patterns:
            value = score(words, normalise(pattern))
            # ">=" lets later intents win ties, so "ok thanks bye" is a farewell.
            if value and value >= best.confidence:
                best = Match(intent, value, pattern)
    return best if best.confidence >= UNSURE_FROM else Match(None, best.confidence)
