import unittest
import numpy as np
from processing.feature_extraction import extract_features

class TestFeatureExtraction(unittest.TestCase):
    def test_extract_features_valid_data(self):
        """
        Test feature extraction on a known sine wave.
        """
        # Generate a simple sine wave with a known RMS
        fs = 1000  # Sampling frequency
        t = np.linspace(0, 1, fs, endpoint=False)
        amplitude = 2
        data = amplitude * np.sin(2 * np.pi * 50 * t)
        
        features = extract_features(data)

        # Expected RMS of a sine wave is amplitude / sqrt(2)
        expected_rms = amplitude / np.sqrt(2)
        self.assertAlmostEqual(features['rms'], expected_rms, places=2)
        
        # Expected peak is amplitude
        self.assertAlmostEqual(features['peak'], amplitude, places=2)

        # Kurtosis and Crest Factor for a sine wave are known
        self.assertAlmostEqual(features['kurtosis'], -1.5, places=2)
        self.assertAlmostEqual(features['crest_factor'], np.sqrt(2), places=2)

    def test_extract_features_empty_data(self):
        """
        Test feature extraction with an empty array.
        """
        data = np.array([])
        features = extract_features(data)
        self.assertEqual(features['rms'], 0)
        self.assertEqual(features['peak'], 0)
        self.assertEqual(features['kurtosis'], 0)

if __name__ == '__main__':
    unittest.main()