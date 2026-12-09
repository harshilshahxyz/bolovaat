"""The whole path: audio in, timed text out."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from . import SAMPLE_RATE
from .asr import Transcriber
from .audio import frames
from .vad import Detector, Segmenter


@dataclass
class Utterance:
    start: float  # seconds from the start of the audio
    end: float
    text: str


def speech_segments(samples: np.ndarray, detector: Detector, segmenter: Segmenter | None = None) -> list[tuple[int, int]]:
    """Find the stretches of speech in `samples`, as (start, end) sample pairs."""
    if hasattr(detector, "reset"):
        detector.reset()
    probabilities = [detector(frame) for frame in frames(samples)]
    return (segmenter or Segmenter()).segments(probabilities, len(samples))


def transcribe(
    samples: np.ndarray,
    transcriber: Transcriber,
    detector: Detector | None = None,
    segmenter: Segmenter | None = None,
) -> list[Utterance]:
    """Transcribe audio. With a detector, the model only ever sees speech."""
    if detector is None:
        spans = [(0, len(samples))] if len(samples) else []
    else:
        spans = speech_segments(samples, detector, segmenter)
    utterances = []
    for a, b in spans:
        text = transcriber(samples[a:b]).strip()
        if text:
            utterances.append(Utterance(a / SAMPLE_RATE, b / SAMPLE_RATE, text))
    return utterances
