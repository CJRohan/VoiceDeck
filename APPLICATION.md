# VoiceDeck application walkthrough

## Follow one “right” command

```text
Browser                                      Local Python process
Start listening
  deck.js → AudioContext → window.js
  Segmenter.push → step → emit
  one 16,000-sample window
        └── POST /predict ────────────────→ app.predict
                                              read_audio ── invalid → 400 / 413 / 415
                                              predict_word
                                                waveform_to_image
                                                normalise → INT8 model → softmax
  act ← label, score, p, rms, ms ←──────── JSON return
   └── gate → ignored / confirm / stop / command
       command → direction → navigate → render → next deck item
```

Flask does not press keys. It returns scores. Browser code decides what happens. No audio is sent to Drive by the local app. The separate Colab demonstration sends one window to its hosted Python runtime.

## 1. Startup and files

- [app.py](app.py) creates Flask, limits request bodies to 64,000 bytes and defines home, predict and oversized. Running it directly serves 127.0.0.1 on port 5555 with one request at a time.
- [src/artifacts.py](src/artifacts.py) locates models relative to its own file, reads config.json, checks the threshold range and reads categories.json. There is no dependency on an outer project folder for normal app use.
- [src/inference.py](src/inference.py) selects QNNPACK and loads avg3-int8.pt once on CPU. eval sets evaluation behaviour. The inference-mode decorator disables gradient bookkeeping. The network graph and trained weights are inside the archive.
- [templates/index.html](templates/index.html) defines the presenter, upload dialog, microphone, status, arrows and progress. home renders the threshold into data-threshold. The page loads gate.js and polls.js before deck.js. [style.css](static/style.css) controls appearance.
- [models](models/) also contains NOTEBOOKS.md, two ResNet study snapshots (v05 extended and v06 reviewed), VoiceDeck_efficiency for training and export, VoiceTech_model_building for the full training and inference study and VoiceTech_demo for the model walkthrough and single-clip prediction. None is imported at app startup. The demo embeds a copy of the model and settings. Refresh it separately if the deployment changes.
- requirements.txt pins Flask, NumPy and PyTorch. requirements-training.txt adds notebook and analysis packages. README.md explains running the app, CHANGELOG.md records changes and .gitignore excludes generated files, data and local environments. The __init__.py files mark Python packages. tools/check_setup.py runs a silent prediction as a quick installation check.

## 2. Continuous listening

In [deck.js](static/deck.js), mic.onclick creates a session with its own gate and queue, opens a 16 kHz audio context, requests one microphone channel and loads [window.js](static/window.js). WordBuffer extends AudioWorkletProcessor. Its constructor wires the segmenter's emit callback to the message port. process feeds the first input channel to the segmenter, then returns true to keep listening.

[segment.js](static/segment.js) implements Segmenter. Its constructor starts the noise floor at 0.001. push clips samples to ±1 and fills a 320-sample frame. step calculates RMS every 20 ms. While idle, a quiet frame updates the loudness estimate to 0.95 × old floor + 0.05 × current RMS. This estimate changes the decision threshold. It does not subtract noise from the waveform.

- Speech starts above max(0.004, 3 × floor). Once active, the multiplier falls to 2. Up to five preceding quiet frames retain the beginning of a word.
- Six consecutive quiet frames (120 ms) end a candidate. Four through fifty loud frames qualify. The buffer stores at most the first fifty frames including context. A valid segment is placed near the centre of a zero-filled one-second array. reset clears the candidate and keeps the floor.
- Two words with a gap shorter than 120 ms may merge. A soft word might never start. The model gets completed segments, not fifty predictions per second.
- The message handler queues predictions in order. An arrival with three already pending stops listening. predict sends binary audio to Flask with a 1.5 second timeout. stop releases tracks and closes the audio session. A session identity check prevents stale responses from acting.

## 3. Prediction and the full response

[src/webio.py](src/webio.py) read_audio checks application/octet-stream, exact length, finite values and absolute amplitude at most 1.01. One second × 16,000 samples × four bytes equals 64,000 bytes. The body contains no sample-rate metadata. A byte count alone cannot verify how it was recorded.

[src/preprocessing.py](src/preprocessing.py) builds triangular mel filters and a Hann window once. waveform_to_image pads or crops the waveform, computes a 400-sample Fourier transform every 160 samples, squares magnitudes and combines them into 64 mel bands. It converts power to decibels relative to the loudest bin, clamps to −80 through 0, rescales to 0–1 and resizes to 128 × 128. predict_word repeats the image across three channels, normalises them and adds the batch dimension. The input shape is 1 × 3 × 128 × 128.

The model uses 2 × 2 average pooling followed by three stride-two convolution stages with 16, 32 and 64 channels. Each stage includes a residual block. Adaptive 2 × 2 pooling leaves 256 values. The linear layer gives twelve logits. Softmax converts them to probabilities.

| Key | Meaning |
|---|---|
| label | Name at the maximum probability index in categories.json |
| score | Largest probability, before the browser threshold |
| p | All twelve probabilities in label order, including unknown and silence |
| rms | Loudness of the submitted second, distinct from frame RMS |
| ms | Server handler timing, excluding the browser |

## 4. Decisions, slides and polls

[gate.js](static/gate.js) createGate returns a function that remembers a confirmation deadline. A non-finite score, a score below 0.75 or a label outside the ten commands returns an empty action. A first stop requests confirmation. A second stop strictly before five seconds disconnects. Another accepted command cancels the pending confirmation. Ignored predictions do not clear it.

In deck.js, act updates the status, manages the confirmation prompt and forwards commands. command serialises actions with a bounded queue, updates yes/no only on polls and shows or hides notes on on/off. An accepted label can have no visible effect, for example yes on a PDF page. Buttons and keyboard shortcuts call command directly. Escape stops listening immediately.

- load reads the demo Voice_Deck_Guide.pdf and questions.txt or the chosen local PDF (up to 100 MiB) and optional text (up to 64 KiB). present opens PDF.js and replaces the deck only after the first item renders.
- [polls.js](static/polls.js) buildDeck parses page number | question, inserts polls after each page and adds a summary if there are questions. It rejects invalid pages, malformed lines, more than 100 questions or questions over 180 characters. direction maps right/go and left to horizontal motion, down and up to vertical motion.
- current returns the active item. el selects DOM elements and make creates them. hint updates position, progress and guidance. render creates a canvas, a poll or the summary. navigate checks boundaries, animates the change and handles go at the end by clearing answers and restarting.
- static/vendor contains PDF.js, its worker, licence, character maps, colour profiles, fonts and WebAssembly support. These bundled dependencies let PDFs render offline.

## 5. What the evidence establishes

See the [test guide](tests/README.md) for each command, assertion and dependency. The original four tests were present in the repository. The additional parity, replay, timing and navigation scripts originally ran from the local evidence directory. The organised versions make their logic available in tests/. Exact replay still needs external inputs.

A perfect parity result means two inference paths agree, even if both are wrong. In the synthetic replay “next” scored about 0.930 for “left”, passing the threshold and potentially moving backwards. Measuring the frequency of that problem requires a separate live evaluation. The ten-command model has no “next” class.
