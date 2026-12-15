import numpy as np, torch
from torch.nn import functional as F
SAMPLE_RATE = 16000
N_FFT = 400
HOP = 160
N_MELS = 64
IMAGE_SIZE = 128
mel_edges = np.linspace(0, 2595 * np.log10(1 + 8000 / 700), N_MELS + 2)
hz_edges = 700 * (10 ** (mel_edges / 2595) - 1)
frequencies = np.linspace(0, 8000, N_FFT // 2 + 1)
filters = np.zeros((N_MELS, len(frequencies)), dtype=np.float32)
for index in range(N_MELS):
    rising = (frequencies - hz_edges[index]) / (hz_edges[index + 1] - hz_edges[index])
    falling = (hz_edges[index + 2] - frequencies) / (hz_edges[index + 2] - hz_edges[index + 1])
    filters[index] = np.maximum(0, np.minimum(rising, falling))
MEL_FILTER = torch.from_numpy(filters)
WINDOW = torch.hann_window(N_FFT)
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(3, 1, 1)
def waveform_to_image(wave):
    audio = torch.as_tensor(wave, dtype=torch.float32).flatten()
    audio = audio[:SAMPLE_RATE]
    audio = F.pad(audio, (0, max(0, SAMPLE_RATE - len(audio))))
    spectrum = torch.stft(audio, n_fft=N_FFT, hop_length=HOP, window=WINDOW, return_complex=True)
    power = spectrum.abs().square()
    mel_power = MEL_FILTER @ power
    decibels = 10 * torch.log10(mel_power.clamp_min(1e-10))
    decibels = decibels - decibels.max()
    image = (decibels.clamp(-80, 0) + 80) / 80
    image = F.interpolate(image[None, None], size=(IMAGE_SIZE, IMAGE_SIZE), mode="bilinear", align_corners=False)
    return image[0]
