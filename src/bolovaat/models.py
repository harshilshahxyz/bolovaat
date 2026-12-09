"""Our own models: where they live and how they are loaded.

Every model we train gets a folder under `models/`:

    models/bolovaat-1/
        model.json    the card: what it was tuned from, on what, and how to read it
        weights/      the model files themselves

The card is in git and the weights are not, so the repo always says which
models exist and how each was made, even on a machine that has not downloaded
them. See models/README.md for the full layout.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from . import asr
from .asr import Transcriber

MODELS_DIR = "models"
CARD = "model.json"

# One reader per way of storing a model. Each takes a folder or a Hugging Face
# id and returns a transcriber. A shrunk or converted model gets its own entry.
READERS = {
    "transformers": lambda source: asr.load_transformers(source),
}


class NotReady(Exception):
    """One of our models was asked for but cannot be loaded yet."""


@dataclass
class Card:
    name: str  # the folder name, and what `--model` takes
    folder: Path
    base: str | None = None  # the model this was fine-tuned from
    format: str = "transformers"  # which reader opens the weights
    hub: str | None = None  # Hugging Face id the weights are published under
    about: dict = field(default_factory=dict)  # the rest of the card, as written

    @property
    def weights(self) -> Path:
        return self.folder / "weights"

    @property
    def has_weights(self) -> bool:
        """True when there are model files on this machine. Hidden files do not count."""
        return self.weights.is_dir() and any(not p.name.startswith(".") for p in self.weights.iterdir())

    @property
    def source(self) -> str | None:
        """Where to read the model from: this machine first, then the hub."""
        return str(self.weights) if self.has_weights else self.hub


def read_card(folder) -> Card:
    """Read the card in a model folder."""
    folder = Path(folder)
    path = folder / CARD
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        raise ValueError(f"{path}: not valid JSON ({err})") from err
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected fields inside {{ }}, like the card in models/bolovaat-1")
    return Card(
        name=folder.name,
        folder=folder,
        base=data.pop("base", None) or None,
        format=data.pop("format", None) or "transformers",
        hub=data.pop("hub", None) or None,
        about=data,
    )


def cards(root=MODELS_DIR) -> list[Card]:
    """Every model under `root` that has a card, sorted by name."""
    return [read_card(path.parent) for path in sorted(Path(root).glob(f"*/{CARD}"))]


def find(name: str, root=MODELS_DIR) -> Card | None:
    """The card for `name`, or None when we have no model called that."""
    if not name or name.startswith(".") or "/" in name or "\\" in name:
        return None  # a Hugging Face id or a path, never one of our names
    path = Path(root) / name / CARD
    return read_card(path.parent) if path.is_file() else None


def load(name: str, root=MODELS_DIR) -> Transcriber:
    """Turn a model name into a transcriber.

    The name of one of our models (a folder under `root`) is read from its
    weights. Anything else is passed on as a Hugging Face id.
    """
    card = find(name, root)
    if card is None:
        return asr.load_transformers(name)
    if card.source is None:
        raise NotReady(
            f'{card.name} has a card but no weights yet. Put the model files in '
            f'{card.weights}/ or set "hub" in {card.folder / CARD}.'
        )
    if card.format not in READERS:
        raise NotReady(
            f"{card.name} is stored as {card.format!r}, which nothing here can read yet. "
            f"Known formats: {', '.join(sorted(READERS))}."
        )
    return READERS[card.format](card.source)
