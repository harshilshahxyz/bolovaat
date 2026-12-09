"""Reading audio and cutting it into fixed-size frames."""
from __future__ import annotations

import wave
from typing import Iterator

import numpy as np

from . import FRAME, SAMPLE_RATE

_CONVERT_HINT = "Convert it with: ffmpeg -i in.m4a -ac 1 -ar 16000 -c:a pcm_s16le out.wav"


def read_wav(path) -> np.ndarray:
    """Read a 16 kHz, 16-bit PCM WAV file as mono float32 samples in [-1, 1].

    Stereo files are averaged to mono. Any other sample rate or sample format
    is refused, because resampling badly would quietly change the results.
    """
    try:
        with wave.open(str(path), "rb") as w:
            rate, width, channels = w.getframerate(), w.getsampwidth(), w.getnchannels()
            raw = w.readframes(w.getnframes())
    except wave.Error as err:
        raise ValueError(f"{path}: not a PCM WAV file ({err}). {_CONVERT_HINT}") from err
    if width != 2:
        raise ValueError(f"{path}: expected 16-bit samples, got {8 * width}-bit. {_CONVERT_HINT}")
    if rate != SAMPLE_RATE:
        raise ValueError(f"{path}: expected {SAMPLE_RATE} Hz, got {rate} Hz. {_CONVERT_HINT}")
    samples = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if channels > 1:
        samples = samples.reshape(-1, channels).mean(axis=1).astype(np.float32)
    return samples


def write_wav(path, samples) -> None:
    """Write mono float samples in [-1, 1] as a 16 kHz, 16-bit PCM WAV file."""
    pcm = (np.clip(np.asarray(samples, dtype=np.float32), -1.0, 1.0) * 32767.0).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm.tobytes())


def frames(samples, size: int = FRAME) -> Iterator[np.ndarray]:
    """Yield consecutive full frames. A trailing partial frame is dropped."""
    for start in range(0, len(samples) - size + 1, size):
        yield samples[start:start + size]
