import math

from bolovaat.wer import compare, normalize


def test_normalize_drops_case_and_punctuation():
    assert normalize("Hello, World! Don't stop—it's on-device.") == [
        "hello", "world", "don't", "stop", "it's", "on", "device",
    ]


def test_curly_apostrophe_matches_straight():
    assert normalize("it’s") == normalize("it's")


def test_identical_text_has_no_errors():
    counts = compare("Hello, world.", "hello world")
    assert counts.errors == 0 and counts.wer == 0.0


def test_substitution():
    counts = compare("the cat sat", "the hat sat")
    assert (counts.substitutions, counts.deletions, counts.insertions) == (1, 0, 0)
    assert counts.wer == 1 / 3


def test_deletion():
    counts = compare("the cat sat", "the sat")
    assert (counts.substitutions, counts.deletions, counts.insertions) == (0, 1, 0)


def test_insertion():
    counts = compare("the cat", "the big cat")
    assert (counts.substitutions, counts.deletions, counts.insertions) == (0, 0, 1)


def test_nothing_transcribed_is_all_deletions():
    counts = compare("one two", "")
    assert counts.deletions == 2 and counts.wer == 1.0


def test_wer_can_exceed_one():
    assert compare("hi", "hi there you all").wer == 3.0


def test_empty_reference():
    assert compare("", "").wer == 0.0
    assert math.isinf(compare("", "word").wer)


def test_counts_add_up_across_clips():
    total = compare("the cat sat", "the hat sat") + compare("on the mat today", "on the mat today")
    assert total.words == 7 and total.errors == 1
    assert total.wer == 1 / 7
