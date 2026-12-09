"""Score a model on a folder of recordings.

The folder holds pairs with the same name: `clip.wav` is the audio and
`clip.txt` is what was actually said.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .asr import Transcriber
from .audio import read_wav
from .pipeline import transcribe
from .vad import Detector, Segmenter
from .wer import Counts, compare


@dataclass
class Row:
    name: str
    counts: Counts
    hypothesis: str


@dataclass
class Report:
    rows: list[Row] = field(default_factory=list)

    @property
    def total(self) -> Counts:
        total = Counts()
        for row in self.rows:
            total = total + row.counts
        return total


def find_pairs(folder) -> list[tuple[Path, Path]]:
    """Every .wav in `folder` that has a .txt beside it, sorted by name."""
    pairs = []
    for wav in sorted(Path(folder).glob("*.wav")):
        txt = wav.with_suffix(".txt")
        if txt.exists():
            pairs.append((wav, txt))
    return pairs


def evaluate(
    folder,
    transcriber: Transcriber,
    detector: Detector | None = None,
    segmenter: Segmenter | None = None,
) -> Report:
    report = Report()
    for wav, txt in find_pairs(folder):
        utterances = transcribe(read_wav(wav), transcriber, detector, segmenter)
        hypothesis = " ".join(u.text for u in utterances)
        reference = txt.read_text(encoding="utf-8")
        report.rows.append(Row(wav.stem, compare(reference, hypothesis), hypothesis))
    return report
