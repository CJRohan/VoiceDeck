"""Compare the three validation clips against archived notebook probabilities."""
import argparse
import json
from pathlib import Path
import wave

import numpy as np
import torch
from torch.nn import functional as F
from torch.utils.data import Dataset

from app import app
from src.artifacts import BASE, labels

FILES = ['left/b00dff7e_nohash_0.wav', 'right/19b05529_nohash_0.wav', 'go/541120c7_nohash_0.wav']


def notebook_predictor(archive):
    # Only use this option with the trusted local training notebook and export.
    cells = json.loads((BASE / 'VoiceDeck_efficiency.ipynb').read_text())['cells']
    sources = [''.join(c['source']) for c in cells if c['cell_type'] == 'code']
    features, = [s for s in sources if 'def waveform_to_image(' in s]
    dataset, = [s for s in sources if 'class CommandDataset(' in s]
    scope = dict(torch=torch, np=np, F=F, Dataset=Dataset)
    exec(features, scope)
    exec(dataset.split('train_dataset =')[0], scope)
    model = torch.jit.load(str(archive), map_location='cpu').eval()

    @torch.inference_mode()
    def predict(samples):
        image = scope['waveform_to_image'](samples)
        inputs, _ = scope['CommandDataset']([image], [0], augment=False)[0]
        return model(inputs[None]).softmax(1)[0].tolist()
    return predict


def read_clip(path):
    with wave.open(str(path)) as audio:
        if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (16000, 1, 2):
            raise ValueError('Expected 16 kHz mono PCM16')
        x = np.frombuffer(audio.readframes(16000), '<i2').astype('float32') / 32768
    return np.pad(x, (0, 16000 - len(x))).astype('<f4')


def compare(folder, archive):
    saved = json.loads(Path(__file__).with_name('reference.json').read_text())
    predict = notebook_predictor(archive) if archive else None
    client = app.test_client()
    for filename in FILES:
        label = filename.split('/')[0]
        samples = read_clip(folder / filename)
        expected = predict(samples) if predict else saved[label]
        response = client.post('/predict', data=samples.tobytes(), content_type='application/octet-stream')
        if response.status_code != 200 or response.json['label'] != label or len(response.json['p']) != 12:
            raise AssertionError(response.json)
        scores = response.json['p']
        print(filename, 'live notebook' if predict else 'saved reference', max(expected),
              'Flask', max(scores), 'max difference', max(abs(np.array(expected)-scores)))
        np.testing.assert_allclose(scores, expected, rtol=0, atol=.0005, equal_nan=False)
        np.testing.assert_allclose(expected, saved[label], rtol=0, atol=.0005, equal_nan=False)
        if labels[int(np.argmax(expected))] != label:
            raise AssertionError('Unexpected label order')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    parser.add_argument('--original', type=Path)
    args = parser.parse_args()
    compare(args.folder, args.original)
