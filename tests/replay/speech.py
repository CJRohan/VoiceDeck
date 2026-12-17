"""Replay five external synthetic WAVs through the real segmenter, Flask and gate."""
import argparse
import json
from pathlib import Path
import subprocess
import wave

import numpy as np
from app import app
from src.artifacts import threshold

HERE = Path(__file__).resolve().parent


def replay(folder):
    client = app.test_client()
    for word in ('right', 'go', 'left', 'yes', 'next'):
        with wave.open(str(folder / (word + '-16.wav'))) as audio:
            if (audio.getframerate(), audio.getnchannels(), audio.getsampwidth()) != (16000, 1, 2):
                raise ValueError('Expected mono PCM16 at 16 kHz')
            samples = np.frombuffer(audio.readframes(audio.getnframes()), '<i2')
        raw = (samples.astype('float32') / 32768).astype('<f4').tobytes()
        window = subprocess.check_output(['node', 'segment.cjs'], cwd=HERE, input=raw)
        response = client.post('/predict', data=window, content_type='application/octet-stream')
        if response.status_code != 200:
            raise ValueError(response.json)
        result = response.json
        script = """const data=JSON.parse(require('fs').readFileSync(0,'utf8'))
        process.stdout.write(require('../../static/gate.js')(data.threshold)(data))"""
        action = subprocess.check_output(['node', '-e', script], cwd=HERE, text=True,
                                         input=json.dumps(dict(result, threshold=threshold)))
        expected = '' if word == 'next' else word
        print(word, result['label'], round(result['score'], 6), action or 'reject',
              'correct' if expected == action else 'ERROR')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path)
    replay(parser.parse_args().folder)
