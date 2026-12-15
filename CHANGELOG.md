# Voice Deck update log

## 15 December 2026 — Local notebook setup

Training now prefers extracted audio or the archive in data/. The guide links to the source archive. The notebook checks its SHA-256 before extraction and skips incomplete final packets in temporal replay. Drive is opt-in. Added a one-epoch quick check and [training instructions](models/TRAINING.md). The application still runs offline with its existing model.

## 15 December 2026 — Starter-style layout

Separated runtime code into src/ and added tools/check_setup.py. Kept the notebook with the exported files in models/.

## 15 December 2026 — Training notebook

Added models/VoiceDeck_efficiency.ipynb with portable data paths and metadata export. No retraining or checkpoint replacement.

## 15 December 2026 — Model packaging and configuration

- Moved inference, features and the unchanged model into models/. Renamed classes.json to categories.json without changing label order.
- Set confidence_threshold to 0.75 in models/config.json. Flask passes this value to the browser. Restart Flask and reload after edits.
- Moved the test suite into tests/ and added a configuration test. All four tests passed. The gate rejected 0.749 and accepted 0.75 for go. The Week 5 simulated microphone replay opened the first poll at 97.7%.
- Earlier replay measurements used 0.85. The lower threshold has not been evaluated on a full replay set.

## 15 December 2026 — Navigation labels (214cc23)

- The buttons now read **← Left** and **Right →**. The final button reads **Go ↻** to match the spoken restart command. The poll prompt asks for **go**.
- The model and 0.85 acceptance threshold are unchanged. "Next" and "back" remain unsupported. In a synthetic speech check, "next" scored 0.930 for "left". Matching the labels to the vocabulary reduces confusion but does not prevent false triggers.
- All three Python unit tests passed. In Chrome, Right opened the first poll, Left returned to page one, 12 advances reached the summary and Go restarted the deck without a page exception. A separate simulated microphone replay of "go" opened poll one at 98.5% confidence.
- Direct Flask probabilities matched the original notebook export across all 12 outputs for three validation clips. No final test data was used.

## 15 December 2026 — Initial release (8cae068)

Offline PDF presentation, optional text polls, browser speech segmentation and a local INT8 classifier. See [setup and limitations](README.md).
