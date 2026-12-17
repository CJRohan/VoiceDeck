import math
import unittest
from unittest.mock import patch

import numpy as np

from app import app
from src.artifacts import labels


class PredictionContract(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def post(self, raw, mime='application/octet-stream'):
        return self.client.post('/predict', data=raw, content_type=mime)

    def test_full_response(self):
        for samples in (np.zeros(16000), .2 * np.sin(np.arange(16000) * .1)):
            with self.subTest(peak=samples.max()):
                response = self.post(samples.astype('<f4').tobytes())
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.is_json)
                data = response.json
                self.assertEqual(set(data), {'label', 'score', 'p', 'ms', 'rms'})
                scores = data['p']
                self.assertIsInstance(scores, list)
                self.assertEqual(len(scores), 12)
                for value in scores + [data['score'], data['ms'], data['rms']]:
                    self.assertIn(type(value), (int, float))
                    self.assertTrue(math.isfinite(value) and value >= 0)
                self.assertLessEqual(max(scores), 1)
                self.assertAlmostEqual(sum(scores), 1, places=5)
                self.assertEqual(data['score'], max(scores))
                self.assertEqual(data['label'], labels[scores.index(max(scores))])
                self.assertAlmostEqual(data['rms'], np.sqrt(np.mean(samples**2)), places=6)

    @patch('app.predict_word')
    def test_invalid_messages_before_inference(self, predict):
        cases = [
            (b'', 400, 'Send exactly one second of audio'),
            (bytes(400), 400, 'Send exactly one second of audio'),
            (bytes(64004), 413, 'Audio window too long')
        ]
        for value in (np.nan, np.inf, 1.1):
            cases.append((np.full(16000, value, '<f4').tobytes(), 400, 'Invalid amplitude'))
        text = self.post(b'x', 'text/plain')
        self.assertEqual(text.status_code, 415)
        self.assertEqual(text.json, {'error': 'Expected 16 kHz mono float32 audio'})
        for raw, status, message in cases:
            with self.subTest(length=len(raw), message=message):
                response = self.post(raw)
                self.assertEqual(response.status_code, status)
                self.assertEqual(response.json, {'error': message})
        predict.assert_not_called()
