import numpy as np
import pytest

from bolovaat import SAMPLE_RATE


@pytest.fixture
def clip():
    """Build test audio from parts, e.g. clip([("quiet", 1.0), ("loud", 0.5)]).

    "quiet" is faint room noise at about -60 dBFS. "loud" is a 220 Hz tone at
    about -17 dBFS on top of the same noise, standing in for speech.
    """

    def build(parts):
        rng = np.random.default_rng(0)
        chunks = []
        for kind, seconds in parts:
            n = int(seconds * SAMPLE_RATE)
            chunk = rng.standard_normal(n) * 0.001
            if kind == "loud":
                chunk = chunk + 0.2 * np.sin(2 * np.pi * 220.0 * np.arange(n) / SAMPLE_RATE)
            chunks.append(chunk)
        return np.concatenate(chunks).astype(np.float32)

    return build
