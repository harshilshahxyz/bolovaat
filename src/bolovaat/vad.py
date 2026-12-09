"""Voice activity detection.

Two separate jobs live here:

1. A detector gives each 32 ms frame a speech probability between 0 and 1.
2. The Segmenter turns that stream of probabilities into utterances.

Any detector works with the Segmenter, so the detector can be swapped without
touching the rest of the pipeline.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, Iterable

import numpy as np

from . import FRAME, SAMPLE_RATE

Detector = Callable[[np.ndarray], float]  # one frame in, speech probability out

_FRAME_MS = 1000.0 * FRAME / SAMPLE_RATE


class EnergyVAD:
    """Loudness-based detector with a tracked noise floor.

    This is the no-dependency baseline, used for tests and quick checks. A
    frame counts as speech when it is `margin_db` louder than the background.
    It assumes the audio starts with background noise, not mid-word, and it
    cannot tell speech from any other loud sound. Use SileroVAD for real work.
    """

    def __init__(self, margin_db: float = 12.0, min_db: float = -55.0, rise_db_per_s: float = 1.0):
        self.margin_db = margin_db
        self.min_db = min_db  # never call anything quieter than this speech
        self._rise = rise_db_per_s * _FRAME_MS / 1000.0
        self._floor: float | None = None

    def reset(self) -> None:
        self._floor = None

    def __call__(self, frame: np.ndarray) -> float:
        rms = float(np.sqrt(np.mean(np.square(frame, dtype=np.float64)))) if len(frame) else 0.0
        db = 20.0 * math.log10(max(rms, 1e-6))
        # The floor follows quiet frames at once and creeps up slowly otherwise,
        # so it recovers if the room gets noisier.
        self._floor = db if self._floor is None else min(db, self._floor + self._rise)
        threshold = max(self._floor + self.margin_db, self.min_db)
        return 1.0 / (1.0 + math.exp(-(db - threshold) / 3.0))


class SileroVAD:
    """Silero VAD, a small neural detector (MIT licence).

    Needs the `vad` extra: pip install -e ".[vad]"
    """

    def __init__(self):
        import torch
        from silero_vad import load_silero_vad

        self._torch = torch
        self._model = load_silero_vad()

    def reset(self) -> None:
        self._model.reset_states()

    def __call__(self, frame: np.ndarray) -> float:
        chunk = self._torch.from_numpy(np.ascontiguousarray(frame, dtype=np.float32))
        return float(self._model(chunk, SAMPLE_RATE).item())


@dataclass
class Segmenter:
    """Turns per-frame speech probabilities into utterances.

    An utterance starts when the probability reaches `start_threshold` and ends
    after `min_silence_ms` of frames below `end_threshold`. The gap between the
    two thresholds stops a wavering probability from chopping one sentence into
    pieces. Each utterance is widened by `pre_roll_ms` at the start, so the
    first word is not clipped, and by `post_roll_ms` at the end.
    """

    start_threshold: float = 0.5
    end_threshold: float = 0.35
    min_speech_ms: int = 250
    min_silence_ms: int = 500
    pre_roll_ms: int = 300
    post_roll_ms: int = 100

    def segments(self, probabilities: Iterable[float], n_samples: int | None = None) -> list[tuple[int, int]]:
        """Return utterances as (start_sample, end_sample) pairs, end exclusive."""
        min_speech = math.ceil(self.min_speech_ms / _FRAME_MS)
        min_silence = max(1, math.ceil(self.min_silence_ms / _FRAME_MS))

        runs: list[tuple[int, int]] = []  # (first frame, frame after the last)
        start: int | None = None
        quiet = 0
        count = 0
        for i, p in enumerate(probabilities):
            count = i + 1
            if start is None:
                if p >= self.start_threshold:
                    start, quiet = i, 0
            elif p < self.end_threshold:
                quiet += 1
                if quiet >= min_silence:
                    runs.append((start, i - quiet + 1))
                    start = None
            else:
                quiet = 0
        if start is not None:
            runs.append((start, count - quiet))

        total = count * FRAME if n_samples is None else n_samples
        pre = self.pre_roll_ms * SAMPLE_RATE // 1000
        post = self.post_roll_ms * SAMPLE_RATE // 1000
        out: list[tuple[int, int]] = []
        for first, after in runs:
            if after - first < min_speech:
                continue
            a = max(0, first * FRAME - pre)
            b = min(total, after * FRAME + post)
            if out and a <= out[-1][1]:
                out[-1] = (out[-1][0], b)
            else:
                out.append((a, b))
        return out
