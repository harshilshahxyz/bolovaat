# Our models

This folder is where the models we fine-tune live. One folder per model, named after the model.

```
models/
  bolovaat-1/
    model.json    in git       the card: what it was tuned from, on what, and how to read it
    results.md    in git       before and after on the test set
    weights/      not in git   the model files themselves
```

**Status: `bolovaat-1` is an empty place.** It has a card and nothing else. No base model has been chosen and nothing has been trained.

## Why it is split this way

- **The card and the results are in git.** They are small text files. The repo always says which models exist and how each one was made, even on a machine that has never downloaded the weights.
- **The weights are not.** They are large, and they stay private until a licence is chosen. Git ignores everything in a model folder except `model.json` and `results.md`, so checkpoints or converted copies can sit beside `weights/` without being committed by accident.

## The card

| Field | What goes in it |
|---|---|
| `base` | Hugging Face id of the model this was fine-tuned from. `bolovaat compare` scores it as the "before". |
| `base_licence` | The licence of the base model. It decides whether what we build on it can be sold. |
| `format` | How the weights are stored, which picks the reader. Only `transformers` exists so far. |
| `hub` | Hugging Face id the weights are published under, once they are. Used when `weights/` is empty. |
| `licence` | The licence we release the model under. |
| `trained_on` | What it was trained on: hours of audio, number of speakers, where the audio came from. |
| `trained` | The date training finished. |
| `notes` | Anything else worth knowing. |

The code reads `base`, `format` and `hub`. The other fields are for people, and any extra field is kept as written.

## Putting a fine-tuned model in

1. Save the complete model into `models/bolovaat-1/weights/`. For a Hugging Face model that means `model.save_pretrained(...)` and `processor.save_pretrained(...)` into the same folder. If it was trained with LoRA, merge the adapter into the base model first, because an adapter on its own is not a whole model.
2. Fill in `model.json`.
3. Check that it is found:

   ```bash
   bolovaat models
   ```

4. Score it against its base on the same recordings, and paste the output into `results.md`:

   ```bash
   bolovaat compare recordings/ --model bolovaat-1 --vad silero
   ```

## Using it

The name of one of our models works anywhere a Hugging Face id does:

```bash
bolovaat eval recordings/ --model bolovaat-1 --vad silero
```

```python
from bolovaat import models
from bolovaat.pipeline import transcribe

model = models.load("bolovaat-1")
utterances = transcribe(samples, model)
```

Weights on this machine are used first. If `weights/` is empty and the card has a `hub` id, the model is downloaded from there. Run the commands from the repo folder, or pass `--models-dir`.

## The next model

Make a new folder: `models/bolovaat-2/`, with its own card. A model's name is its folder name. Do not overwrite a model whose numbers have been published. A new training run gets a new folder, so the old numbers stay tied to the weights that produced them.

A model can name one of ours as its `base`. `bolovaat compare` then scores the two against each other.

## Not decided yet

- **The base model.** This is step 2 of the plan in the main README. `base` stays empty until then.
- **Where other people download the weights.** The `hub` field assumes the Hugging Face Hub.
- **The licence.**
- **The form that runs on the device.** The shrunk or converted model from step 4 will be its own `format` with its own reader in `src/bolovaat/models.py`, once the hardware is chosen.
