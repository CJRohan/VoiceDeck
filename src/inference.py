from .artifacts import BASE, config, labels
from .preprocessing import torch, waveform_to_image, MEAN, STD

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
