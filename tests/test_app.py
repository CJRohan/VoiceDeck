import unittest
import json
from pathlib import Path
import numpy as np
from app import app

class VoiceDeckTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_configured_threshold(self):
        folder = Path(__file__).resolve().parents[1] / "models"
        config = json.loads((folder / "config.json").read_text())
        page = self.client.get("/").get_data(as_text=True)
        self.assertIn(f'data-threshold="{config["confidence_threshold"]}"', page)

    def test_presentation(self):
        for path in ['/', '/static/Voice_Deck_Guide.pdf', '/static/vendor/pdf.min.mjs', '/static/questions.txt']:
            with self.client.get(path) as response:
                self.assertEqual(response.status_code, 200)

    def test_silence(self):
        response = self.send(np.zeros(16000))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['label'], 'silence')
        self.assertEqual(len(response.json['p']), 12)
        self.assertAlmostEqual(sum(response.json['p']), 1, places=5)

    def send(self, samples):
        return self.client.post('/predict', data=samples.astype('<f4').tobytes(),
                                content_type='application/octet-stream')

    def test_invalid_audio(self):
        self.assertEqual(self.client.post('/predict', data='wrong').status_code, 415)
        self.assertEqual(self.send(np.zeros(100)).status_code, 400)
        self.assertEqual(self.send(np.zeros(16001)).status_code, 413)
        self.assertEqual(self.send(np.full(16000, np.nan)).status_code, 400)

if __name__ == '__main__':
    unittest.main()
