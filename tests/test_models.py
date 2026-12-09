import json
from pathlib import Path

import pytest

from bolovaat import models
from bolovaat.audio import write_wav
from bolovaat.cli import main


def _model(root, name, weights=False, **card):
    """Make a model folder under `root` with the given card fields."""
    folder = root / name
    folder.mkdir(parents=True)
    (folder / "model.json").write_text(json.dumps(card), encoding="utf-8")
    if weights:
        (folder / "weights").mkdir()
        (folder / "weights" / "config.json").write_text("{}", encoding="utf-8")
    return folder


def _recordings(folder, clip):
    folder.mkdir()
    audio = clip([("quiet", 0.5), ("loud", 1.0), ("quiet", 0.5)])
    for name, said in [("a", "hello world"), ("b", "good morning")]:
        write_wav(folder / f"{name}.wav", audio)
        (folder / f"{name}.txt").write_text(said, encoding="utf-8")


@pytest.fixture
def asked(monkeypatch):
    """Stand in for Hugging Face and record every model that gets loaded."""
    sources = []

    def fake(source):
        sources.append(source)
        return lambda samples: "hello world"

    monkeypatch.setattr("bolovaat.asr.load_transformers", fake)
    return sources


def test_every_folder_with_a_card_is_a_model(tmp_path):
    _model(tmp_path, "b-2", base="b-1")
    _model(tmp_path, "b-1", base="org/base")
    (tmp_path / "scratch").mkdir()  # no card, so not a model
    assert [card.name for card in models.cards(tmp_path)] == ["b-1", "b-2"]
    assert models.cards(tmp_path / "missing") == []


def test_the_card_keeps_fields_the_code_does_not_use(tmp_path):
    _model(tmp_path, "m", base="org/base", format=None, hub=None, licence="MIT", trained_on="3 hours, 1 speaker")
    card = models.find("m", tmp_path)
    assert (card.base, card.format, card.hub) == ("org/base", "transformers", None)
    assert card.about == {"licence": "MIT", "trained_on": "3 hours, 1 speaker"}


def test_weights_on_this_machine_win_over_the_hub(tmp_path):
    _model(tmp_path, "local", weights=True, hub="us/local")
    _model(tmp_path, "remote", hub="us/remote")
    _model(tmp_path, "empty")
    assert models.find("local", tmp_path).source == str(tmp_path / "local" / "weights")
    assert models.find("remote", tmp_path).source == "us/remote"
    assert models.find("empty", tmp_path).source is None


def test_hidden_files_do_not_count_as_weights(tmp_path):
    folder = _model(tmp_path, "m")
    (folder / "weights").mkdir()
    (folder / "weights" / ".DS_Store").write_text("", encoding="utf-8")
    assert not models.find("m", tmp_path).has_weights


def test_ids_and_paths_are_never_our_models(tmp_path):
    _model(tmp_path, "m")
    for name in ["openai/whisper-base.en", "./m", "../m", str(tmp_path / "m"), "", "other"]:
        assert models.find(name, tmp_path) is None


def test_our_model_is_read_from_its_weights(tmp_path, asked):
    _model(tmp_path, "m", weights=True)
    assert models.load("m", tmp_path)(None) == "hello world"
    assert asked == [str(tmp_path / "m" / "weights")]


def test_any_other_name_goes_to_hugging_face(tmp_path, asked):
    models.load("openai/whisper-base.en", tmp_path)
    assert asked == ["openai/whisper-base.en"]


def test_a_card_without_weights_is_not_ready(tmp_path, asked):
    _model(tmp_path, "m")
    with pytest.raises(models.NotReady, match="no weights yet"):
        models.load("m", tmp_path)
    assert asked == []


def test_a_format_nothing_can_read_is_not_ready(tmp_path, asked):
    _model(tmp_path, "m", weights=True, format="onnx")
    with pytest.raises(models.NotReady, match="onnx"):
        models.load("m", tmp_path)
    assert asked == []


def test_a_broken_card_names_its_file(tmp_path):
    (tmp_path / "m").mkdir()
    (tmp_path / "m" / "model.json").write_text("{not json", encoding="utf-8")
    with pytest.raises(ValueError, match="model.json"):
        models.find("m", tmp_path)


def test_the_cards_in_this_repo_can_be_read():
    ours = models.cards(Path(__file__).parent.parent / "models")
    assert all(card.format in models.READERS for card in ours)


def test_models_command(tmp_path, capsys):
    _model(tmp_path, "b-1", weights=True, base="org/base")
    _model(tmp_path, "b-2", base="b-1", hub="us/b-2")
    _model(tmp_path, "b-3")
    assert main(["models", "--models-dir", str(tmp_path)]) == 0
    assert capsys.readouterr().out.splitlines() == [
        f"b-1: tuned from org/base, weights in {tmp_path / 'b-1' / 'weights'}/",
        "b-2: tuned from b-1, weights on Hugging Face as us/b-2",
        "b-3: base model not chosen, no weights yet",
    ]


def test_models_command_with_nothing_there(tmp_path, capsys):
    assert main(["models", "--models-dir", str(tmp_path)]) == 0
    assert "No models" in capsys.readouterr().out


def test_eval_takes_the_name_of_our_model(tmp_path, clip, capsys, monkeypatch):
    _recordings(tmp_path / "rec", clip)
    _model(tmp_path / "models", "ours", weights=True)
    weights = str(tmp_path / "models" / "ours" / "weights")
    said = {weights: "hello world"}
    monkeypatch.setattr("bolovaat.asr.load_transformers", lambda source: (lambda samples: said[source]))
    assert main(["eval", str(tmp_path / "rec"), "--model", "ours", "--models-dir", str(tmp_path / "models")]) == 0
    assert "a: WER 0.0%" in capsys.readouterr().out


def test_eval_of_our_model_before_it_has_weights(tmp_path, clip, capsys, asked):
    _recordings(tmp_path / "rec", clip)
    _model(tmp_path / "models", "ours")
    assert main(["eval", str(tmp_path / "rec"), "--model", "ours", "--models-dir", str(tmp_path / "models")]) == 1
    assert "no weights yet" in capsys.readouterr().out
    assert asked == []


def test_compare_scores_our_model_against_its_base(tmp_path, clip, capsys, monkeypatch):
    _recordings(tmp_path / "rec", clip)
    _model(tmp_path / "models", "ours", weights=True, base="org/base")
    weights = str(tmp_path / "models" / "ours" / "weights")
    said = {"org/base": "hello word", weights: "hello world"}
    monkeypatch.setattr("bolovaat.asr.load_transformers", lambda source: (lambda samples: said[source]))
    assert main(["compare", str(tmp_path / "rec"), "--model", "ours", "--models-dir", str(tmp_path / "models")]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "before  org/base: WER 75.0%  (3 errors / 4 words)",
        "after   ours: WER 50.0%  (2 errors / 4 words)",
        "2 clip(s): 1 better, 0 worse, 1 the same",
    ]


def test_compare_needs_one_of_our_models(tmp_path, clip, capsys, asked):
    _recordings(tmp_path / "rec", clip)
    args = ["compare", str(tmp_path / "rec"), "--model", "openai/whisper-base.en", "--models-dir", str(tmp_path / "models")]
    assert main(args) == 1
    assert "not one of our models" in capsys.readouterr().out
    assert asked == []


def test_compare_needs_a_base_on_the_card(tmp_path, clip, capsys, asked):
    _recordings(tmp_path / "rec", clip)
    _model(tmp_path / "models", "ours", weights=True)
    assert main(["compare", str(tmp_path / "rec"), "--model", "ours", "--models-dir", str(tmp_path / "models")]) == 1
    assert 'no "base"' in capsys.readouterr().out
    assert asked == []


def test_compare_does_not_load_the_base_when_ours_is_missing(tmp_path, clip, capsys, asked):
    _recordings(tmp_path / "rec", clip)
    _model(tmp_path / "models", "ours", base="org/base")
    assert main(["compare", str(tmp_path / "rec"), "--model", "ours", "--models-dir", str(tmp_path / "models")]) == 1
    assert "no weights yet" in capsys.readouterr().out
    assert asked == []
