# Voice Deck update log

## 15 December 2026 — Navigation labels (214cc23)

- The buttons now read **← Left** and **Right →**. The final button reads **Go ↻** to match the spoken restart command. The poll prompt asks for **go**.
- The model and 0.85 acceptance threshold are unchanged. "Next" and "back" remain unsupported. In a synthetic speech check, "next" scored 0.930 for "left". Matching the labels to the vocabulary reduces confusion but does not prevent false triggers.
- All three Python unit tests passed. In Chrome, Right opened the first poll, Left returned to page one, 12 advances reached the summary and Go restarted the deck without a page exception. A separate simulated microphone replay of "go" opened poll one at 98.5% confidence.
- Direct Flask probabilities matched the original notebook export across all 12 outputs for three validation clips. No final test data was used.

## 15 December 2026 — Initial release (8cae068)

Offline PDF presentation, optional text polls, browser speech segmentation and a local INT8 classifier. See [setup and limitations](README.md).
