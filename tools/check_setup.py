"""Run from the repository root with python tools/check_setup.py."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import app
from src.artifacts import config, labels

if __name__ == '__main__':
    client = app.test_client()
    response = client.post('/predict', data=bytes(64000), content_type='application/octet-stream')
    if response.status_code != 200 or response.json['label'] != 'silence' or len(response.json['p']) != len(labels):
        raise RuntimeError('Unexpected response to a one-second silent input')
    print(config, response.json['label'], response.json['score'])
