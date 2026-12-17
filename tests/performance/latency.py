"""Measure the same warm Flask handler interval returned by /predict."""
import argparse
from pathlib import Path
import numpy as np
from app import app
from tests.parity.compare import read_clip


def measure(path):
    body = read_clip(path).tobytes() if path else bytes(64000)
    client = app.test_client()
    times = []
    for i in range(110):
        response = client.post('/predict', data=body, content_type='application/octet-stream')
        if response.status_code != 200:
            raise ValueError(response.json)
        if i >= 10:
            times.append(response.json['ms'])
    print(path or 'silence', '100 requests in ms, first / median / p95',
          times[0], *np.percentile(times, [50, 95]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('wav', nargs='?', type=Path)
    measure(parser.parse_args().wav)
