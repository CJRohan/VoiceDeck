from pathlib import Path
import json
from .features import torch, waveform_to_image, MEAN, STD

BASE = Path(__file__).resolve().parent
config = json.loads((BASE / "config.json").read_text())
threshold = config["confidence_threshold"]
if type(threshold) not in (int, float) or not 0 <= threshold <= 1:
    raise ValueError("confidence_threshold must be between 0 and 1")
labels = json.loads((BASE / config["categories_file"]).read_text())
# Load the trained network once, then reuse it for every word.
torch.backends.quantized.engine='qnnpack'
model=torch.jit.load(str(BASE / config["model_file"]),map_location='cpu')
model.eval()


@torch.inference_mode()
def predict_word(wave):
    image = waveform_to_image(wave).repeat(3, 1, 1)
    normalised = (image - MEAN) / STD
    probabilities = model(normalised[None]).softmax(1)[0]
    return labels[int(probabilities.argmax())], probabilities.tolist()
