# Voice Deck

Present a PDF and answer yes/no polls using ten spoken commands. A local Flask server runs a compact PyTorch keyword classifier on the CPU. The browser renders slides with bundled PDF.js and separates spoken words before sending them to the local model. No account, training data or cloud inference is needed.

## Run on macOS

Use Python 3.12 and Chrome. The model uses the QNNPACK backend. Download and extract the repository ZIP or clone it, then open a terminal in the folder containing `app.py`.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python app.py
```

Open [Voice Deck on localhost](http://127.0.0.1:5555). The first installation needs internet. After installation you can start the offline app with `.venv/bin/python app.py`. Use Control+C in the server terminal to stop Flask. The supplied versions were tested on a Mac. TorchScript and the quantisation APIs may emit deprecation warnings.

## Project layout

- `app.py` serves the interface and routes prediction requests.
- `models/` contains the INT8 model, configuration, ordered categories and training notebook.
- `src/` loads artefacts, validates audio, builds features and runs inference. TorchScript already includes the network graph.
- `tools/check_setup.py` checks the application and model with synthetic silence.
- `tests/` contains Flask tests. Run `python -m unittest -v` from the repository root.
- `templates/` and `static/` contain the presenter interface and local assets.

Edit `confidence_threshold` in [models/config.json](models/config.json) as a fraction between 0 and 1. Restart Flask and reload the browser. The browser applies the threshold after prediction. Lower values can accept more unintended words. Keep the category order aligned with the model outputs.

## Optional training

[Open the training notebook](models/VoiceDeck_efficiency.ipynb) to compare pooling and convolution settings, train the temporal model and export INT8 checkpoints. Training is optional. The Flask app uses the bundled checkpoint.

In a separate Python 3.12 environment install the repository requirements, then run:

```sh
python -m pip install jupyterlab pandas matplotlib soundfile scikit-learn
jupyter lab models/VoiceDeck_efficiency.ipynb
```

Extract [Speech Commands v2](https://storage.googleapis.com/download.tensorflow.org/data/speech_commands_v0.02.tar.gz) into `data/speech_commands_v0.02/` in the repository or set `KWS_DATA_HOME` to the parent of that directory. For Colab, put the archive in `My Drive/VoiceDeck/data/`. Each run writes a fresh `runs/<timestamp>/comparison/` folder. Review the scores before replacing the deployed model, categories and config together.

## Try it

The example deck includes five polls. Click **Start listening**, grant microphone access and say **go** to open the first poll. Say **yes** or **no** and then **go** to continue. Pause about a quarter of a second between words. Turn listening off while explaining slides to reduce accidental actions.

| Say | Keyboard | Action |
|---|---|---|
| Right or down | → or ↓ | Advance horizontally or vertically |
| Left or up | ← or ↑ | Go back |
| Go | G | Continue, or restart and clear answers at the end |
| Yes or no | Y or N | Select or change a poll response |
| On or off | — | Show or hide hints |
| Stop twice within five seconds | Escape | Stop listening. Escape works immediately |

## Your files

Choose **Open PDF** and select an unlocked PDF up to 100 MB. Export PowerPoint or Keynote to PDF first. The browser provides page transitions. Original slide builds, macros and video are not supported.

Optionally select a UTF-8 text file with one question per line. The number is the PDF page after which the question appears. Repeating a page number places consecutive questions in file order.

```text
2 | Should we keep the smaller model?
2 | Would you also test it on another CPU?
5 | Is latency important here?
```

Use up to 100 questions and 180 characters per question, within 64 KB. See [the example file](static/questions.txt). The summary shows one response per question on this device. Unanswered questions appear as skipped. Opening the file chooser stops listening. The PDF and answers stay in the tab. Restarting, refreshing or loading a new deck clears the responses. The app does not save microphone audio.

## Recognition limits

**“Next” can move the deck backwards.** The vocabulary includes **left**, but not **next** or **ext**. During informal use these sounds sometimes triggered **left**, a false positive. The supported **go** command also sometimes produced no action, a missed command. The frequency of either problem in live speech is unknown. Use **right** or **down** to advance, or use the arrow keys.

The browser estimates loudness every 20 ms. Six quiet frames end a segment. Soft, rapid or joined words can be missed or merged. The classifier scores ten commands plus unknown and silence. The controller requires a command score of at least 0.75 by default. A high score can still be wrong, and rejection can occur before the model sees a clip.

### Evidence and next experiments

The INT8 model classified 1,123 of 1,199 isolated validation clips correctly (93.66%). In a separate development replay, it accepted 172 of 200 single commands correctly. One false action occurred across 20 unrelated word clips and ten short background excerpts. These are small, reused development samples. They do not establish false activations per hour or a live error rate for “next” or “go”.

- Build a separate, licensed set of similar-sounding noncommands including “next” and “ext”. Count how often each triggers **left**. Include conversational audio and report false actions per hour.
- Trace missed **go** attempts through segmentation, predicted class and threshold rejection. Measure **go** recall and false activations together before changing its threshold.
- Compare adding confusing examples to the unknown class against a higher acceptance threshold for **left**. If “next” is intended as a command, train it explicitly and map it to forward navigation. Reserve independent test recordings for the final comparison.

## Implementation and attribution

- [Browser segmentation](static/segment.js) → [Flask route](app.py) → [log-mel features](src/preprocessing.py) → [INT8 inference](src/inference.py) → [command gate](static/gate.js) → [slide controller](static/deck.js).
- The model uses average pooling and 3×3 residual filters. The repository contains the exported model and [label order](models/categories.json). The public export omits local debugging paths. The training notebook is included. Datasets and experiment runs remain separate.
- Training used [Google Speech Commands v2](https://storage.googleapis.com/download.tensorflow.org/data/speech_commands_v0.02.tar.gz) by Pete Warden and contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The recordings are not included.
- [Mozilla PDF.js](https://github.com/mozilla/pdf.js) 5.6.205 is bundled with its [licence](static/vendor/LICENSE). AI assistance supported implementation, tests, analysis and documentation.

See the [update log](CHANGELOG.md) for interface changes and verification results.
