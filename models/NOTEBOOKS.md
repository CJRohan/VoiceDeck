# Voice Tech in Google Colab

For a live demonstration, upload **[VoiceTech_demo.ipynb](VoiceTech_demo.ipynb)** alone. The final cell prints the embedded INT8 model and lets you record one second or upload an audio clip. It displays the prediction and all 12 scores. No dataset or Drive mount is needed.

## Run the complete study

1. Open [Google Colab](https://colab.research.google.com/) and choose **File → Upload notebook**. Select [VoiceTech_model_building.ipynb](VoiceTech_model_building.ipynb).
2. Download [Speech Commands v2](https://storage.googleapis.com/download.tensorflow.org/data/speech_commands_v0.02.tar.gz). Keep the archive name unchanged. Choose one location below and set `USE_DRIVE` in section 1.1 to match.
3. Choose **Runtime → Run all**. If using Drive, approve the mount when prompted. The notebook extracts the archive and downloads pretrained ResNet weights automatically. No other project files are required.

| Storage | Archive location | USE_DRIVE |
|---|---|---|
| Google Drive | `My Drive/VoiceDeck/data/speech_commands_v0.02.tar.gz` | `True` |
| Colab Files panel | `/content/data/speech_commands_v0.02.tar.gz` | `False` (default) |

**Run all** loads the audio, checks the split, runs the experiments, compares validation results, exports an INT8 model and reloads it for example predictions. This can take multiple hours. The discussion describes earlier measurements. New results can differ.

Each run creates a separate folder under `My Drive/VoiceDeck/runs/` or `/content/runs/`. The final model and JSON files are in its `deployment/` folder. Files under `/content/` outside mounted Drive are temporary. The bundled Flask model stays unchanged.

## Other notebooks

- [VoiceDeck_efficiency.ipynb](VoiceDeck_efficiency.ipynb) uses the same archive and storage settings. It covers the compact CNNs, temporal model and INT8 comparisons only.
- [ResNet v05](ResNet_v05_extended.ipynb) and [ResNet v06](ResNet_v06_reviewed.ipynb) are earlier experiment snapshots. Open them to review the extended trials and the reviewed results. Neither is required by the main notebook.

[Earlier checkpoints](https://drive.google.com/drive/folders/10kZXhpbcBS4_uDivJofpYsjKLBgpvWdf) · Speech Commands by Pete Warden and contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
