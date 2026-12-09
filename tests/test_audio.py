import wave

import numpy as np
import pytest

from bolovaat import FRAME, SAMPLE_RATE
from bolovaat.audio import frames, read_wav, write_wav


def _write_raw(path, pcm, rate=SAMPLE_RATE, channels=1, width=2):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(width)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())


def test_wav_round_trip(tmp_path, clip):
    audio = clip([("quiet", 0.2), ("loud", 0.2)])
    write_wav(tmp_path / "a.wav", audio)
    back = read_wav(tmp_path / "a.wav")
    assert back.dtype == np.float32 and len(back) == len(audio)
    assert np.allclose(back, audio, atol=1e-4)


def test_stereo_is_mixed_to_mono(tmp_path):
    left = np.full(1000, 16384, dtype="<i2")
    right = np.zeros(1000, dtype="<i2")
    _write_raw(tmp_path / "s.wav", np.stack([left, right], axis=1), channels=2)
    mono = read_wav(tmp_path / "s.wav")
    assert len(mono) == 1000
    assert np.allclose(mono, 0.25, atol=1e-4)


def test_wrong_sample_rate_is_refused(tmp_path):
    _write_raw(tmp_path / "r.wav", np.zeros(100, dtype="<i2"), rate=44100)
    with pytest.raises(ValueError, match="16000 Hz"):
        read_wav(tmp_path / "r.wav")


def test_wrong_sample_width_is_refused(tmp_path):
    _write_raw(tmp_path / "w.wav", np.zeros(100, dtype="u1"), width=1)
    with pytest.raises(ValueError, match="16-bit"):
        read_wav(tmp_path / "w.wav")


def test_non_wav_file_is_refused(tmp_path):
    (tmp_path / "x.wav").write_bytes(b"this is not audio")
    with pytest.raises(ValueError, match="ffmpeg"):
        read_wav(tmp_path / "x.wav")


def test_frames_drop_the_partial_tail():
    got = list(frames(np.zeros(FRAME * 2 + 10, dtype=np.float32)))
    assert [len(f) for f in got] == [FRAME, FRAME]
