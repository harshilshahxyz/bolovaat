"""Speech-to-text models.

A transcriber is any function that takes 16 kHz mono float32 samples and
returns text. The rest of the package only depends on that shape, so the model
behind it can change freely.
"""
from __future__ import annotations

from typing import Callable

import numpy as np

from . import SAMPLE_RATE

Transcriber = Callable[[np.ndarray], str]


def load_transformers(model_id: str, **pipeline_options) -> Transcriber:
    """Wrap a Hugging Face speech-recognition model as a transcriber.

    Needs the `asr` extra: pip install -e ".[asr]"
    Extra keyword arguments go straight to `transformers.pipeline`.
    """
    from transformers import pipeline

    pipe = pipeline("automatic-speech-recognition", model=model_id, **pipeline_options)

    def transcribe(samples: np.ndarray) -> str:
        audio = {"raw": np.asarray(samples, dtype=np.float32), "sampling_rate": SAMPLE_RATE}
        return pipe(audio)["text"].strip()

    return transcribe
