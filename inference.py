from pathlib import Path
import json
from features import torch, waveform_to_image, MEAN, STD

BASE = Path(__file__).resolve().parent
labels=json.loads((BASE/'classes.json').read_text())
# Load the trained network once, then reuse it for every word.
torch.backends.quantized.engine='qnnpack'
model=torch.jit.load(str(BASE/'avg3-int8.pt'),map_location='cpu')
model.eval()


@torch.inference_mode()
def predict_word(wave):
    image = waveform_to_image(wave).repeat(3, 1, 1)
    normalised = (image - MEAN) / STD
    probabilities = model(normalised[None]).softmax(1)[0]
    return labels[int(probabilities.argmax())], probabilities.tolist()
