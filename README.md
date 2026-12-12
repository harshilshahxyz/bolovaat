# bolovaat

bolovaat is an iPhone app: you talk, the words turn into text on the phone, and the note shows up on an e-ink reader. It is free on the [App Store](https://apps.apple.com/us/app/bolovaat/id6844530296). This repository holds two things:

- **[The speech model](#the-speech-model)** we are building for it, with the tools that measure it. This is the Python code in `src/`, `tests/` and `models/`.
- **[The website](#the-website)**, live at https://bolovaat.com/. This is `index.html` and the other pages at the top of the folder.

The app's own code lives in [xteink-terminal/iphone-app](https://github.com/harshilshahxyz/xteink-terminal/tree/main/iphone-app).

## The speech model

Today the app turns speech into text with the recognition built into iOS. This is our own model for that step.

Small speech-to-text that runs on the device, with voice activity detection in front of it so the model only works when someone is talking. Built in public.

**Status: day one.** The plumbing and the measuring tools are here and tested. The base model is chosen: Whisper small.en (`openai/whisper-small.en`). Nothing has been trained yet, and there are no accuracy numbers. The place for the fine-tuned model is set up in `models/`.

### How it fits together

```
audio, 16 kHz mono
  -> detector      every 32 ms: how likely is this frame to be speech?
  -> segmenter     joins frames into utterances, keeping 300 ms of lead-in
                   so the first word is not clipped
  -> model         speech-to-text, run only on the utterances
  -> transcript    text with start and end times
```

Each stage only knows the shape of the next one. A detector is a function from one frame to a probability, and a model is a function from samples to text, so either can be replaced without touching the rest.

### What is in the repo

| File | What it does |
|---|---|
| `src/bolovaat/audio.py` | Reads and writes 16 kHz WAV files, cuts audio into frames |
| `src/bolovaat/vad.py` | Two detectors (a loudness baseline and a Silero wrapper) and the segmenter |
| `src/bolovaat/asr.py` | Wraps any Hugging Face speech-recognition model as a transcriber |
| `src/bolovaat/models.py` | Finds and loads our own models by name |
| `src/bolovaat/pipeline.py` | Audio in, timed text out |
| `src/bolovaat/wer.py` | Word error rate, with substitution, deletion and insertion counts |
| `src/bolovaat/evaluate.py` | Scores a model on a folder of recordings |
| `src/bolovaat/cli.py` | The `bolovaat` command |
| `models/` | Where our fine-tuned models live, one folder each. See [`models/README.md`](models/README.md) |
| `tests/` | 54 tests covering everything above except the two model wrappers |

### Set up

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
```

Find the speech in a recording:

```bash
bolovaat segments recording.wav
```

Score a model. This needs the model libraries, which are a large download:

```bash
pip install -e ".[asr,vad]"
bolovaat eval recordings/ --model openai/whisper-base.en --vad silero
```

`recordings/` holds pairs with the same name: `clip.wav` is the audio and `clip.txt` is what was said. Audio must be 16 kHz, mono, 16-bit WAV. To convert:

```bash
ffmpeg -i in.m4a -ac 1 -ar 16000 -c:a pcm_s16le out.wav
```

Recordings and model weights are ignored by git and stay on your machine.

### Our own model

Models we fine-tune live in `models/`, one folder each. The card (`model.json`) says what the model was tuned from and on what, and it is in git. The weights sit beside it and are not. [`models/README.md`](models/README.md) has the layout and the steps for putting a model in.

```bash
bolovaat models                                    # what we have, and where its weights are
bolovaat eval recordings/ --model bolovaat-1       # our model's name works like any model id
bolovaat compare recordings/ --model bolovaat-1    # against the model it was tuned from, same recordings
```

`bolovaat-1` has a base model, Whisper small.en, and no weights yet. `bolovaat models` lists it that way, and the other two stop with a message saying the weights are missing.

### Not done yet

- The Silero and Hugging Face wrappers (`SileroVAD`, `load_transformers`) are written but have not been run. That includes loading a model from `models/`.
- There is no live microphone capture. Everything works on files.
- Scoring leaves numbers as written, so "twenty" and "20" count as different words.
- No licence has been chosen.

### Plan

1. Record a first test set of our own speech and publish word error rates for small off-the-shelf models on it.
2. Pick the target hardware. The base model is chosen: Whisper small.en (`openai/whisper-small.en`), English only, 244M parameters.
3. Fine-tune, put the result in `models/bolovaat-1/`, and publish before and after on the same test set with `bolovaat compare`.
4. Shrink the model and measure speed and memory on the device.
5. Make it streaming, so text appears while the person is still talking.

## The website

Live at **https://bolovaat.com/**

### Pages

| File | What it is |
| --- | --- |
| `index.html` | The home page. Its styles and its page script are inline. |
| `scene.js` | The drawing at the top of the home page: a voice, a small network and an e-ink reader, drawn live with three.js. |
| `images/` | Real screenshots shown on the home page: the app's Notes, Tasks and reader screens (`app-*.jpg`, from the App Store set; they show version 1.1 and want retaking with the 1.2 set) and the reader's own screens (`reader-*.png`, 800 × 480). |
| `tools/reader-screens.cpp` | Renders the `reader-*.png` screens from the real reader firmware, with the same note, tasks, date, time and battery as the app screenshots. |
| `scene.webp` | A still picture of that drawing. It shows first, and stays if the live drawing cannot run. |
| `vendor/three/` | three.js r187, minified, with its MIT licence. The site loads it from here, not from a CDN. |
| `og.png` | The picture shown when someone shares a link to the site. |
| `model.html` | The speech model: what it will do, the plan, and where it is. |
| `privacy.html` | Privacy policy for the iPhone app and this site. |
| `support.html` | Help and contact for the iPhone app. |
| `pages.css` | Styles shared by the two text pages. |

There is no build step.

### The drawing and the colours

The drawing at the top of the home page sets the site's colours: a pale blush page (`#F1E4DC`), charcoal ink, and beads in clay, sage and ivory. The colours are the variables at the top of `index.html` and `pages.css`. Orange (`--app`) is the iPhone app's own colour and only appears inside the phone's screen.

`scene.js` builds the drawing from the lists at the top of the file: `VOICE` (the rods and beads on the left), `LAYERS` (the network) and `READER`. The reader is drawn as an Xteink X4 Pro showing the firmware's Notes screen. A bead runs along the wires from the voice to the reader, and the next few words of a note (`NOTES`) show up on its page each time one arrives. With "reduce motion" turned on, the drawing stands still.

The drawing sits in the How it works section. The labels over it (the axes on the voice, the request above the reader, the size of the page) are plain HTML in `index.html`, in the `.notes` box. Each one is placed in the drawing's own units with `--x` and `--y`, so if a part of the drawing moves in `scene.js`, move its label to match. They show when the drawing is at least 900px wide. `scene.js` tells the page where the note is as it travels (the `bolovaat:stage` event), which lights the step under the drawing and fills in the request.

What the labels and captions say comes from the app's code: the microphone is read with `AVAudioEngine`, speech becomes text with Apple's `SpeechAnalyzer`, and the note goes to the reader as `POST /text` in plain text. If the app changes how it does one of these, change the label.

### The screenshots

Every picture of the app and the reader shows the same afternoon: Mon, Dec 7, about 3:26 PM, the reader at 98%, the morning note and the four tasks from the App Store screenshots. If one picture changes, change its partner so they still agree.

The reader screens come from the real firmware. To render them again, copy `tools/reader-screens.cpp` into `native-firmware/x4pro-terminal/test/host/` in the [xteink-terminal](https://github.com/harshilshahxyz/xteink-terminal) repo, build it the way `docs/media/make-stills.sh` builds `stills.cpp`, and convert `out/site/*.pgm` to PNG. It sets the clock through the firmware's `/time` route, which calls `settimeofday`: run it as a normal user (where that call fails harmlessly) or in a throwaway container, not as root on your own machine.

`scene.webp` and `og.png` are pictures of the still drawing on the page colour. `scene.webp` is 1760 × 640 and shows exactly the `FRAME` set in `scene.js`. If the drawing or the page colour changes, take both pictures again.

### The iPhone app

The app's code lives in [xteink-terminal/iphone-app](https://github.com/harshilshahxyz/xteink-terminal/tree/main/iphone-app), next to the e-ink reader firmware it talks to.

The App Store asks for two public links, and these are the ones to give it:

- Privacy Policy URL: `https://bolovaat.com/privacy.html`
- Support URL: `https://bolovaat.com/support.html`

If the app changes what it does with data, change `privacy.html` and its "Last updated" date in the same commit.

### Preview locally

Opening `index.html` straight from the folder shows the still picture, because browsers do not load JavaScript modules from a file. To see the live drawing, serve the folder and open http://localhost:8000/:

```sh
python3 -m http.server
```

### Publish with GitHub Pages

1. Make the repository public (or use a plan that allows Pages on private repositories).
2. Go to Settings → Pages.
3. Under "Build and deployment", choose "Deploy from a branch", then `main` and `/ (root)`.

### The custom domain

The site is served at `bolovaat.com`. The `CNAME` file in this folder tells GitHub Pages which domain to answer on, and the domain's DNS (at GoDaddy) points at GitHub Pages: four `A` records for the bare domain and a `CNAME` for `www`.

The older `harshilshahxyz.github.io/bolovaat/` addresses redirect to the domain.

## Contact

Support emails go to harshilshah.nc@gmail.com.
