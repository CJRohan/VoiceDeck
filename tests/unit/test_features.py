import unittest
import numpy as np
import torch
from src.preprocessing import waveform_to_image


class FeatureTests(unittest.TestCase):
    def test_pad_and_crop(self):
        clip = np.sin(np.arange(8000) * .2).astype('float32')
        second = np.pad(clip, (0, 8000))
        image = waveform_to_image(second)
        self.assertEqual(tuple(image.shape), (1, 128, 128))
        self.assertTrue(torch.isfinite(image).all())
        self.assertTrue(0 <= image.min() <= image.max() <= 1)
        torch.testing.assert_close(image, waveform_to_image(clip))
        torch.testing.assert_close(image, waveform_to_image(np.r_[second, clip]))
