from bolovaat.audio import write_wav
from bolovaat.cli import main
from bolovaat.evaluate import evaluate


def _recordings(folder, clip):
    audio = clip([("quiet", 0.5), ("loud", 1.0), ("quiet", 0.5)])
    write_wav(folder / "a.wav", audio)
    (folder / "a.txt").write_text("Hello, world.", encoding="utf-8")
    write_wav(folder / "b.wav", audio)
    (folder / "b.txt").write_text("good morning", encoding="utf-8")
    write_wav(folder / "no-transcript.wav", audio)


def test_evaluate_scores_every_pair(tmp_path, clip):
    _recordings(tmp_path, clip)
    report = evaluate(tmp_path, lambda samples: "hello word")
    assert [row.name for row in report.rows] == ["a", "b"]
    assert report.rows[0].counts.substitutions == 1
    assert report.total.words == 4 and report.total.errors == 3
    assert report.total.wer == 0.75


def test_segments_command(tmp_path, clip, capsys):
    write_wav(tmp_path / "x.wav", clip([("quiet", 1.0), ("loud", 1.0), ("quiet", 1.0)]))
    assert main(["segments", str(tmp_path / "x.wav")]) == 0
    assert "1 segment(s)" in capsys.readouterr().out


def test_eval_command(tmp_path, clip, capsys, monkeypatch):
    _recordings(tmp_path, clip)
    monkeypatch.setattr("bolovaat.asr.load_transformers", lambda model_id: (lambda samples: "hello world"))
    assert main(["eval", str(tmp_path), "--model", "stand-in", "--vad", "energy"]) == 0
    out = capsys.readouterr().out
    assert "a: WER 0.0%" in out
    assert "TOTAL over 2 clip(s): WER 50.0%" in out


def test_eval_command_with_no_recordings(tmp_path, capsys):
    assert main(["eval", str(tmp_path), "--model", "stand-in"]) == 1
    assert "No .wav + .txt pairs" in capsys.readouterr().out
