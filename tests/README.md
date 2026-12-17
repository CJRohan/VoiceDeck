# VoiceDeck tests

Run commands from the repository root with the Python environment in the main README active. The Python tests use the shipped CPU model. No training, microphone, Drive or running Flask server is required. The browser test starts its own temporary server.

## 1. Unit tests

```sh
python -m unittest -v tests.unit.test_features
node --test tests/unit/controller.test.cjs
```

Use a recent Node.js with the built-in test runner. The Python test checks whether short and long waveforms produce the same image as explicit padding or cropping. JavaScript tests import the production files directly. They send generated loud and quiet frames through Segmenter, check the 0.75 gate boundary and five-second stop expiry, and check poll order, parsing errors and directions. Generated frames prove the controller rules, not recognition accuracy.

## 2. Flask integration and response contract

```sh
python -m unittest -v tests.integration.test_app tests.integration.test_contract
python tools/check_setup.py
```

Run **python -m unittest -v** to include the Python unit test as well. The original four tests now live in integration/test_app.py. Flask's test client constructs requests inside Python and dispatches them through app.py. No HTTP socket or browser is involved.

| Method | What a pass means |
|---|---|
| setUp / send | Helpers create a client and convert NumPy samples to little-endian float32 bytes. |
| test_configured_threshold | The value rendered into the page agrees with config.json. |
| test_presentation | The page, example PDF, PDF.js and polls return HTTP 200. This alone does not render a PDF. |
| test_silence | A real model prediction on 16,000 zeros returns silence and 12 probabilities summing to one. |
| test_invalid_audio | The original four invalid requests return their expected status codes. |
| test_full_response | Silence and a tone exercise the real model. The five JSON keys, numeric values, probability bounds, sum, top label, score and RMS must agree. |
| test_invalid_messages_before_inference | Seven cases check status and exact message. A mock replaces predict_word only here, so the test can prove invalid audio never reaches it. |

The last two methods and isolated unit checks extend the original MS3 evidence. They were added after submission. A valid schema cannot establish that the predicted word was correct.

## 3. Probability parity

Use the extracted Speech Commands v2 folder described in [notebook guide](../models/NOTEBOOKS.md). Set SC to the folder that contains left/, right/ and go/. No final-test clips are used.

```sh
SC=data/speech_commands_v0.02
python -m tests.parity.compare "$SC"
```

The three validation filenames are pinned in compare.py. read_clip decodes PCM16 and pads to 16,000 samples. compare sends the same samples to the real route and compares every output against reference.json. Those arrays are the original notebook-side vectors from the MS3 evidence, in categories.json order. The check requires the expected class and a maximum absolute difference of at most 0.0005. It prints the actual difference. No audio is bundled.

For an independent recomputation use the **original comparison export**, separate from the app's packaged file. Only run with trusted files. This mode executes the feature cell and CommandDataset definition from the training notebook and loads a TorchScript archive. It never runs the training loop.

```sh
python -m tests.parity.compare "$SC" --original /path/to/comparison/avg3-int8.pt
```

The original export is 199,563 bytes. The application export is 191,946 bytes. Loading the app archive twice would omit the export comparison. The fresh reference must also agree with the archived vectors.

## 4. Synthetic speech replay

```sh
python -m tests.replay.speech /path/to/MS3-evidence
```

Requires Node and five external mono 16 kHz PCM16 WAVs named right-16.wav, go-16.wav, left-16.wav, yes-16.wav and next-16.wav. For exact reproduction use the original macOS Samantha files. A fresh checkout does not contain these. For a new experiment on a Mac with Samantha installed, generate alternatives in a new directory. Voice and OS versions may change the results.

```sh
clips=$(mktemp -d)
for word in right go left yes next; do
  say -v Samantha -o "$clips/$word.aiff" "$word"
  afconvert -f WAVE -d LEI16@16000 -c 1 "$clips/$word.aiff" "$clips/$word-16.wav"
done
python -m tests.replay.speech "$clips"
```

segment.cjs surrounds each word with silence and calls the actual segmenter. speech.py submits the emitted window to Flask and applies the actual gate in Node. The original evidence applied the threshold separately. ERROR means an incorrect action, including accepting “next” as “left”. This descriptive experiment deliberately prints mistakes and continues. A successful process exit only indicates completion.

## 5. Handler timing

```sh
python -m tests.performance.latency "$SC/go/541120c7_nohash_0.wav"
python -m tests.performance.latency
```

The first command uses the report's go clip. The second uses silence. Drop ten warm-ups and report the first retained value, median and 95th percentile over 100 requests. The ms field covers reading the request through prediction and RMS calculation. It excludes JSON transmission, waiting for speech, queuing and page animation. Times vary by machine and load.

## 6. Browser navigation

Use Chrome and Playwright for Node. Install Playwright outside the repository if needed.

```sh
deps=$(mktemp -d)
npm install --prefix "$deps" playwright
NODE_PATH="$deps/node_modules" python -m tests.browser.run
```

run.py binds the current Flask app to a free loopback port. navigation.cjs opens headless Chrome, checks arrow labels, enters the poll, returns to page one, advances twelve times and restarts from the summary. It checks for uncaught page errors and closes the browser. This is a click test. It does not exercise microphone access or spoken words.
