from bolovaat import SAMPLE_RATE
from bolovaat.pipeline import transcribe
from bolovaat.vad import EnergyVAD


def test_the_model_only_sees_speech(clip):
    audio = clip([("quiet", 1.0), ("loud", 0.5), ("quiet", 1.0), ("loud", 0.5), ("quiet", 1.0)])
    seen = []

    def fake_model(samples):
        seen.append(len(samples))
        return "  hello "

    out = transcribe(audio, fake_model, EnergyVAD())
    assert [u.text for u in out] == ["hello", "hello"]
    assert len(seen) == 2
    assert sum(seen) < 0.6 * len(audio)  # 1 s of speech plus padding, out of 4 s
    assert out[0].start < out[0].end <= out[1].start < out[1].end


def test_silence_never_reaches_the_model(clip):
    def fake_model(samples):
        raise AssertionError("the model should not run on silence")

    assert transcribe(clip([("quiet", 2.0)]), fake_model, EnergyVAD()) == []


def test_without_a_detector_the_whole_clip_is_transcribed(clip):
    audio = clip([("quiet", 1.0), ("loud", 1.0)])
    [only] = transcribe(audio, lambda samples: "everything")
    assert (only.start, only.end, only.text) == (0.0, len(audio) / SAMPLE_RATE, "everything")


def test_empty_text_is_dropped(clip):
    audio = clip([("quiet", 1.0), ("loud", 1.0), ("quiet", 1.0)])
    assert transcribe(audio, lambda samples: "   ", EnergyVAD()) == []
