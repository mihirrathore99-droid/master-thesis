# In processing/frequency_analysis.py

import numpy as np
from scipy.fft import fft, fftfreq
import math

def perform_fft(data, fs):
    """
    Performs a Fast Fourier Transform on the input data.

    Args:
        data (np.ndarray): A buffer of time-domain vibration data.
        fs (int): The sampling rate of the data acquisition.

    Returns:
        tuple: A tuple containing:
            - freqs (np.ndarray): The frequency bins.
            - mags (np.ndarray): The corresponding magnitudes of the FFT.
    """
    # Number of sample points
    N = len(data)
    if N == 0:
        return np.array([]), np.array([])

    # Perform the FFT
    yf = fft(data)
    # Calculate the frequency bins
    xf = fftfreq(N, 1 / fs)

    # We only care about the positive frequencies, so take the first half
    # of the arrays.
    xf_positive = xf[:N//2]
    yf_positive_mags = np.abs(yf[:N//2]) * 2.0/N # Multiply by 2.0/N for amplitude

    return xf_positive, yf_positive_mags

def calculate_bearing_fault_frequencies(rpm, n, bd, pd, beta_deg):
    """
    Calculates the four primary bearing fault frequencies.

    Args:
        rpm (float): The current rotational speed of the spindle in RPM.
        n (int): The number of rolling elements (balls).
        bd (float): The diameter of the rolling elements (mm).
        pd (float): The pitch diameter of the bearing (mm).
        beta_deg (float): The contact angle of the bearing in degrees.

    Returns:
        dict: A dictionary containing the names and calculated frequencies (Hz)
              of the four bearing fault types. Returns None if RPM is zero.
    """
    if rpm <= 0:
        return None

    # Convert RPM to Hz
    fr = rpm / 60.0
    # Convert contact angle to radians
    beta_rad = math.radians(beta_deg)

    # Pre-calculate the common term
    common_term = (bd / pd) * math.cos(beta_rad)

    # Fundamental Train Frequency (FTF) - Cage Speed
    ftf = 0.5 * fr * (1 - common_term)

    # Ball Pass Frequency Outer Race (BPFO)
    bpfo = (n / 2.0) * fr * (1 - common_term)

    # Ball Pass Frequency Inner Race (BPFI)
    bpfi = (n / 2.0) * fr * (1 + common_term)

    # Ball Spin Frequency (BSF)
    bsf = (pd / (2.0 * bd)) * fr * (1 - common_term**2)

    return {
        "FTF": ftf,
        "BPFO": bpfo,
        "BPFI": bpfi,
        "BSF": bsf
    }