"""Readability and content-decay helpers used by Voice Guard.

Deterministic and stdlib-only. Syllables are counted with a vowel-group
heuristic, so grades can differ from tools that use a pronunciation
dictionary by roughly half a grade; the same text always gets the same score.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

LONG_SENTENCE_WORDS = 25
DECAY_FLAG_THRESHOLD = 0.20  # flag pages that lost >= 20% of traffic over 90 days

_WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
_SENTENCE_RE = re.compile(r"[^.!?]+[.!?]*")


def count_syllables(word: str) -> int:
    """Approximate syllables: vowel groups, minus a silent final 'e'."""
    w = word.lower().strip("'")
    if not w:
        return 0
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


@dataclass
class Readability:
    words: int
    sentences: int
    syllables: int
    grade: float  # Flesch-Kincaid grade level
    long_sentences: list[str]


def readability(text: str) -> Readability:
    """Flesch-Kincaid grade plus the sentences over LONG_SENTENCE_WORDS words.

    grade = 0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59
    """
    sentences = [s.strip() for s in _SENTENCE_RE.findall(text) if _WORD_RE.search(s)]
    words = _WORD_RE.findall(text)
    if not words:
        raise ValueError("text has no words")
    n_sent = max(1, len(sentences))
    syllables = sum(count_syllables(w) for w in words)
    grade = 0.39 * (len(words) / n_sent) + 11.8 * (syllables / len(words)) - 15.59
    long_ones = [s for s in sentences if len(_WORD_RE.findall(s)) > LONG_SENTENCE_WORDS]
    return Readability(
        words=len(words),
        sentences=n_sent,
        syllables=syllables,
        grade=round(grade, 1),
        long_sentences=long_ones,
    )


def age_multiplier(age_months: float) -> float:
    """Older pages that are losing traffic are the cheapest wins to refresh."""
    if age_months < 6:
        return 0.5
    if age_months < 12:
        return 1.0
    if age_months < 24:
        return 1.5
    return 2.0


def decay_priority(monthly_traffic: float, traffic_decline: float, age_months: float) -> float:
    """Refresh priority = visits lost per month * age multiplier.

    `traffic_decline` is the fractional drop over the last 90 days (0.35 = 35%).
    Pages below DECAY_FLAG_THRESHOLD score 0 so they never enter the queue.
    """
    if monthly_traffic < 0:
        raise ValueError("monthly_traffic must be >= 0")
    if not 0 <= traffic_decline <= 1:
        raise ValueError("traffic_decline must be in [0, 1]")
    if traffic_decline < DECAY_FLAG_THRESHOLD:
        return 0.0
    return round(monthly_traffic * traffic_decline * age_multiplier(age_months), 1)
