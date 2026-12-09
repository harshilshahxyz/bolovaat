from bolovaat import FRAME, SAMPLE_RATE
from bolovaat.pipeline import speech_segments
from bolovaat.vad import EnergyVAD, Segmenter


def seconds(spans):
    return [(a / SAMPLE_RATE, b / SAMPLE_RATE) for a, b in spans]


def test_finds_one_utterance_and_keeps_the_lead_in(clip):
    audio = clip([("quiet", 1.0), ("loud", 1.0), ("quiet", 1.0)])
    [(start, end)] = seconds(speech_segments(audio, EnergyVAD()))
    assert 0.6 <= start <= 0.75  # speech begins at 1.0 s; 300 ms of lead-in is kept
    assert 2.0 <= end <= 2.2


def test_silence_gives_nothing(clip):
    assert speech_segments(clip([("quiet", 3.0)]), EnergyVAD()) == []


def test_short_blip_is_ignored(clip):
    audio = clip([("quiet", 1.0), ("loud", 0.1), ("quiet", 1.0)])
    assert speech_segments(audio, EnergyVAD()) == []


def test_short_pause_stays_one_utterance(clip):
    audio = clip([("quiet", 1.0), ("loud", 0.5), ("quiet", 0.2), ("loud", 0.5), ("quiet", 1.0)])
    assert len(speech_segments(audio, EnergyVAD())) == 1


def test_long_pause_splits_into_two(clip):
    audio = clip([("quiet", 1.0), ("loud", 0.5), ("quiet", 1.0), ("loud", 0.5), ("quiet", 1.0)])
    first, second = speech_segments(audio, EnergyVAD())
    assert first[1] < second[0]


def test_speech_running_to_the_end_is_kept(clip):
    audio = clip([("quiet", 1.0), ("loud", 1.0)])
    [(start, end)] = speech_segments(audio, EnergyVAD())
    assert end == len(audio)


def test_detector_reset_between_clips(clip):
    detector = EnergyVAD()
    loud_first = speech_segments(clip([("quiet", 0.5), ("loud", 1.0), ("quiet", 1.0)]), detector)
    again = speech_segments(clip([("quiet", 0.5), ("loud", 1.0), ("quiet", 1.0)]), detector)
    assert loud_first == again


def test_wavering_probability_does_not_end_the_utterance():
    # 0.4 sits between the end (0.35) and start (0.5) thresholds: still speech.
    probabilities = [0.1] * 5 + [0.9] * 10 + [0.4] * 30 + [0.1] * 20
    spans = Segmenter(pre_roll_ms=0, post_roll_ms=0).segments(probabilities)
    assert spans == [(5 * FRAME, 45 * FRAME)]


def test_padding_never_leaves_the_audio():
    spans = Segmenter().segments([0.9] * 20)
    assert spans == [(0, 20 * FRAME)]


def test_padding_that_overlaps_merges_the_utterances():
    probabilities = [0.9] * 10 + [0.0] * 3 + [0.9] * 10 + [0.0] * 3
    spans = Segmenter(min_silence_ms=64).segments(probabilities)
    assert len(spans) == 1


def test_no_frames_gives_nothing():
    assert Segmenter().segments([]) == []
