import numpy as np
from scipy.signal import butter, lfilter

def butter_bandpass_filter(data, lowcut, highcut, fs, order=5):
    """
    Applies a Butterworth bandpass filter to the data.
    """
    nyq = 0.5 * fs
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype='band')
    y = lfilter(b, a, data)
    return y

def preprocess_data(raw_data, fs, lowcut=10, highcut=400):
    """
    Performs preprocessing on raw vibration data.
    - Applies a bandpass filter to remove noise.
    - Normalizes the data (optional).
    """
    # Detrend data to remove any DC bias
    detrended_data = raw_data - np.mean(raw_data)

    # Apply bandpass filter
    filtered_data = butter_bandpass_filter(detrended_data, lowcut, highcut, fs)

    # --- START OF ADDED CODE ---
    # Optional: Normalization (z-score)
    # Check for zero standard deviation to prevent division by zero
    std_dev = np.std(filtered_data)
    if std_dev == 0:
        # If all values are the same, the normalized data is all zeros.
        return np.zeros_like(filtered_data)
    
    normalized_data = (filtered_data - np.mean(filtered_data)) / std_dev
    # --- END OF ADDED CODE ---

    return normalized_data