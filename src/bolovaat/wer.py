"""Word error rate: the standard score for speech-to-text.

WER = (substitutions + deletions + insertions) / words in the reference.
Lower is better. It can go above 100% when the model invents many words.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_NOT_WORD = re.compile(r"[^\w\s']|_")


def normalize(text: str) -> list[str]:
    """Lower-case, drop punctuation and split into words.

    Apostrophes inside words are kept ("don't"). Numbers are left as written,
    so "twenty" and "20" count as different words.
    """
    text = _NOT_WORD.sub(" ", text.lower().replace("’", "'"))
    words = (w.strip("'") for w in text.split())
    return [w for w in words if w]


@dataclass
class Counts:
    words: int = 0  # words in the reference
    substitutions: int = 0
    deletions: int = 0
    insertions: int = 0

    @property
    def errors(self) -> int:
        return self.substitutions + self.deletions + self.insertions

    @property
    def wer(self) -> float:
        if self.words:
            return self.errors / self.words
        return float("inf") if self.errors else 0.0

    def __add__(self, other: "Counts") -> "Counts":
        return Counts(
            self.words + other.words,
            self.substitutions + other.substitutions,
            self.deletions + other.deletions,
            self.insertions + other.insertions,
        )


def compare(reference: str, hypothesis: str) -> Counts:
    """Count the word errors in `hypothesis` against `reference`.

    Add the Counts of many clips together before reading `.wer`, so long clips
    weigh more than short ones. Memory grows with reference length times
    hypothesis length, so score clips, not hour-long transcripts.
    """
    ref, hyp = normalize(reference), normalize(hypothesis)
    n, m = len(ref), len(hyp)
    cost = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        cost[i][0] = i
    for j in range(1, m + 1):
        cost[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost[i][j] = min(
                cost[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]),
                cost[i - 1][j] + 1,
                cost[i][j - 1] + 1,
            )

    counts = Counts(words=n)
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and cost[i][j] == cost[i - 1][j - 1] + (ref[i - 1] != hyp[j - 1]):
            counts.substitutions += ref[i - 1] != hyp[j - 1]
            i, j = i - 1, j - 1
        elif i > 0 and cost[i][j] == cost[i - 1][j] + 1:
            counts.deletions += 1
            i -= 1
        else:
            counts.insertions += 1
            j -= 1
    return counts
