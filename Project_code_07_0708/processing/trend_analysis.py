# In processing/trend_analysis.py

# Update the function signature to accept absolute thresholds
def analyze_trend(live_features, baseline_features, rms_threshold, kurtosis_threshold):
    """
    Compares live features against calculated statistical thresholds.
    """
    results = {}

    # RMS comparison
    rms_alert = "NORMAL"
    if live_features['rms'] > rms_threshold:
        rms_alert = "HIGH_VIBRATION_ALERT"
    
    # We can still calculate deviation for logging/interest
    results['rms_deviation'] = live_features['rms'] / baseline_features['rms'] if baseline_features['rms'] != 0 else 0
    results['rms_status'] = rms_alert

    # Kurtosis comparison
    kurtosis_alert = "NORMAL"
    if live_features['kurtosis'] > kurtosis_threshold:
        kurtosis_alert = "IMPACT_ALERT"

    results['kurtosis_deviation'] = live_features['kurtosis'] / baseline_features['kurtosis'] if baseline_features['kurtosis'] != 0 else 0
    results['kurtosis_status'] = kurtosis_alert

    return results