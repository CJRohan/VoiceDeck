# Train Voice Deck locally

1. Download [Google Speech Commands v2](https://storage.googleapis.com/download.tensorflow.org/data/speech_commands_v0.02.tar.gz) and put `speech_commands_v0.02.tar.gz` in `VoiceDeck/data/`. The notebook extracts it once. Existing extracted data works too.
2. From the project root, with Python 3.12 and your virtual environment active, run `python -m pip install -r requirements-training.txt` and then `jupyter lab models/VoiceDeck_efficiency.ipynb`.
3. Leave `USE_DRIVE = False` and choose **Run All**. For a one-epoch check, set `QUICK_RUN = True` first.

The app runs without this dataset. Speech Commands is by Pete Warden and contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[Original training checkpoints and earlier notebook](https://drive.google.com/drive/folders/10kZXhpbcBS4_uDivJofpYsjKLBgpvWdf) (access depends on Drive permissions). The ZIP contains 15 epochs and the best checkpoint for each of five models, training histories, comparison results and INT8 exports.
