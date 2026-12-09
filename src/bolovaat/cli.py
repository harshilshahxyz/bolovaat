"""Command line: `bolovaat segments`, `eval`, `compare` and `models`."""
from __future__ import annotations

import argparse

from . import SAMPLE_RATE, models, vad
from .audio import read_wav
from .evaluate import evaluate, find_pairs
from .pipeline import speech_segments


def _detector(name: str):
    if name == "energy":
        return vad.EnergyVAD()
    if name == "silero":
        return vad.SileroVAD()
    return None


def _segments(args) -> int:
    samples = read_wav(args.wav)
    spans = speech_segments(samples, _detector(args.vad))
    for a, b in spans:
        print(f"{a / SAMPLE_RATE:8.2f} {b / SAMPLE_RATE:8.2f}")
    speech = sum(b - a for a, b in spans) / SAMPLE_RATE
    print(f"{len(spans)} segment(s), {speech:.1f} s of speech in {len(samples) / SAMPLE_RATE:.1f} s")
    return 0


def _eval(args) -> int:
    if not find_pairs(args.folder):
        print(f"No .wav + .txt pairs found in {args.folder}")
        return 1
    try:
        model = models.load(args.model, args.models_dir)
    except models.NotReady as err:
        print(err)
        return 1
    report = evaluate(args.folder, model, _detector(args.vad))
    for row in report.rows:
        print(f"{row.name}: WER {row.counts.wer:.1%}  ({row.counts.errors} errors / {row.counts.words} words)")
    total = report.total
    print(
        f"TOTAL over {len(report.rows)} clip(s): WER {total.wer:.1%}  "
        f"(sub {total.substitutions}, del {total.deletions}, ins {total.insertions}, words {total.words})"
    )
    return 0


def _compare(args) -> int:
    card = models.find(args.model, args.models_dir)
    if card is None:
        print(f"{args.model} is not one of our models, so there is no base to compare it with. See `bolovaat models`.")
        return 1
    if not card.base:
        print(f'{card.name} has no "base" in {card.folder / models.CARD}, so there is nothing to compare it with.')
        return 1
    if not find_pairs(args.folder):
        print(f"No .wav + .txt pairs found in {args.folder}")
        return 1
    try:
        tuned = models.load(card.name, args.models_dir)  # ours first, so a missing model fails fast
        base = models.load(card.base, args.models_dir)
    except models.NotReady as err:
        print(err)
        return 1
    detector = _detector(args.vad)
    before = evaluate(args.folder, base, detector)
    after = evaluate(args.folder, tuned, detector)
    for label, name, total in (("before", card.base, before.total), ("after ", card.name, after.total)):
        print(f"{label}  {name}: WER {total.wer:.1%}  ({total.errors} errors / {total.words} words)")
    changes = [b.counts.errors - a.counts.errors for b, a in zip(before.rows, after.rows)]
    better, worse = sum(c > 0 for c in changes), sum(c < 0 for c in changes)
    print(f"{len(changes)} clip(s): {better} better, {worse} worse, {len(changes) - better - worse} the same")
    return 0


def _models(args) -> int:
    found = models.cards(args.models_dir)
    if not found:
        print(f"No models in {args.models_dir}/ yet.")
        return 0
    for card in found:
        if card.has_weights:
            where = f"weights in {card.weights}/"
        elif card.hub:
            where = f"weights on Hugging Face as {card.hub}"
        else:
            where = "no weights yet"
        base = f"tuned from {card.base}" if card.base else "base model not chosen"
        print(f"{card.name}: {base}, {where}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="bolovaat", description="On-device speech-to-text with voice activity detection.")
    commands = parser.add_subparsers(dest="command", required=True)

    seg = commands.add_parser("segments", help="print the speech found in a WAV file, as start and end seconds")
    seg.add_argument("wav")
    seg.add_argument("--vad", choices=["energy", "silero"], default="energy")
    seg.set_defaults(run=_segments)

    ev = commands.add_parser("eval", help="word error rate of a model over a folder of .wav + .txt pairs")
    ev.add_argument("folder")
    ev.add_argument("--model", required=True, help="one of our models, or a Hugging Face id such as openai/whisper-base.en")
    ev.add_argument("--vad", choices=["none", "energy", "silero"], default="none")
    ev.add_argument("--models-dir", default=models.MODELS_DIR, help="where our own models live")
    ev.set_defaults(run=_eval)

    cmp = commands.add_parser("compare", help="one of our models against the model it was tuned from, on the same recordings")
    cmp.add_argument("folder")
    cmp.add_argument("--model", required=True, help="one of our models, for example bolovaat-1")
    cmp.add_argument("--vad", choices=["none", "energy", "silero"], default="none")
    cmp.add_argument("--models-dir", default=models.MODELS_DIR, help="where our own models live")
    cmp.set_defaults(run=_compare)

    ls = commands.add_parser("models", help="list our own models and where their weights are")
    ls.add_argument("--models-dir", default=models.MODELS_DIR, help="where our own models live")
    ls.set_defaults(run=_models)

    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    raise SystemExit(main())
