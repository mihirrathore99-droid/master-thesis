import numpy as np
from scipy.stats import kurtosis, skew

def extract_features(data):
    """
    Extracts a dictionary of key statistical features from a data array.
    """
    if len(data) == 0:
        return {'rms': 0, 'peak': 0, 'kurtosis': 0, 'crest_factor': 0}

    # Time-domain features
    rms = np.sqrt(np.mean(data**2))
    peak = np.max(np.abs(data))
    kurt = kurtosis(data)
    crest_factor = peak / rms if rms != 0 else 0
    
    return {
        'rms': rms,
        'peak': peak,
        'kurtosis': kurt,
        'crest_factor': crest_factor,
        # Add more features as needed
        'skewness': skew(data)
    }