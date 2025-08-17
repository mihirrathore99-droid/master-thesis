# In visualization/realtime_plot.py

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from collections import deque

class RealtimePlot:
    """
    Manages a live plot for vibration signals, feature trends, and FFT.
    """
    def __init__(self, sampling_rate, buffer_size, history_len=100):
        self.sampling_rate = sampling_rate
        self.buffer_size = buffer_size
        
        # Change to 3 subplots instead of 2
        self.fig, (self.ax1, self.ax2, self.ax3) = plt.subplots(3, 1, figsize=(12, 10), constrained_layout=True)

        # --- Signal plot setup (ax1) ---
        self.time_vector = np.linspace(0, buffer_size / sampling_rate, buffer_size)
        self.line1, = self.ax1.plot(self.time_vector, np.zeros(self.buffer_size), 'r-')
        self.ax1.set_title("Real-time Vibration Signal")
        self.ax1.set_xlabel("Time (s)")
        self.ax1.set_ylabel("Normalized Amplitude")
        self.ax1.set_ylim(-5, 5)
        self.ax1.grid(True)

        # --- Features plot setup (ax2) ---
        self.feature_history = {
            'rms': deque(maxlen=history_len),
            'kurtosis': deque(maxlen=history_len)
        }
        self.time_history = deque(maxlen=history_len)
        self.line_rms, = self.ax2.plot([], [], 'b-o', label='RMS')
        self.line_kurt, = self.ax2.plot([], [], 'g-o', label='Kurtosis')
        self.ax2.set_title("Real-time Feature Trends")
        self.ax2.set_xlabel("Time Steps")
        self.ax2.set_ylabel("Value")
        self.ax2.legend()
        self.ax2.grid(True)
        self.step = 0

        # --- START OF NEW CODE: FFT plot setup (ax3) ---
        self.line3, = self.ax3.plot([], [], 'm-', label='FFT')
        self.ax3.set_title("Real-time Frequency Spectrum (FFT)")
        self.ax3.set_xlabel("Frequency (Hz)")
        self.ax3.set_ylabel("Magnitude")
        self.ax3.set_xlim(0, 2000)
        self.ax3.set_ylim(0, 0.1)
        self.ax3.grid(True)

        # Create lines for fault frequencies
        self.fault_lines = []
        self.fault_annotations = []
        colors = ['r', 'c', 'y', 'k']  # Colors for BPFO, BPFI, BSF, FTF
        for i in range(4):
            line = self.ax3.axvline(0, color=colors[i], linestyle='--', lw=1, visible=False)
            self.fault_lines.append(line)
            ann = self.ax3.annotate('', xy=(0, 0), xytext=(0, 0), 
                                  bbox=dict(boxstyle='round,pad=0.5', fc='white', ec='gray', alpha=0.7),
                                  visible=False)
            self.fault_annotations.append(ann)
        # --- END OF NEW CODE ---

    # Update the function signature to accept freqs and mags
    def update(self, signal_data, features, freqs, mags, fault_freqs=None):
        """
        Updates the data for the plots.
        Args:
            signal_data: Time domain signal data
            features: Dictionary containing RMS and kurtosis values
            freqs: Frequency array for FFT plot
            mags: Magnitude array for FFT plot
            fault_freqs: Dictionary containing fault frequencies (BPFO, BPFI, BSF, FTF)
        """
        # Update signal plot
        self.line1.set_ydata(signal_data)

        # Update features plot
        self.time_history.append(self.step)
        self.feature_history['rms'].append(features['rms'])
        self.feature_history['kurtosis'].append(features['kurtosis'])
        self.step += 1
        self.line_rms.set_data(self.time_history, self.feature_history['rms'])
        self.line_kurt.set_data(self.time_history, self.feature_history['kurtosis'])

        # --- START OF NEW CODE: Update FFT plot ---
        self.line3.set_data(freqs, mags)
        # --- END OF NEW CODE ---

        # Update fault frequency lines and annotations
        if fault_freqs:
            fault_names = ["BPFO", "BPFI", "BSF", "FTF"]
            y_lim = self.ax3.get_ylim()
            label_heights = [y_lim[1] * 0.9, y_lim[1] * 0.8, y_lim[1] * 0.7, y_lim[1] * 0.6]
            for i, name in enumerate(fault_names):
                freq = fault_freqs.get(name)
                if freq:
                    self.fault_lines[i].set_xdata([freq, freq])
                    self.fault_annotations[i].set_position((freq + 5, label_heights[i])) # Add small offset
                    self.fault_annotations[i].set_text(f"{name}\n{freq:.1f} Hz")
                    self.fault_annotations[i].set_visible(True)
                else:
                    self.fault_annotations[i].set_visible(False)

        # Adjust axes limits dynamically
        for ax in [self.ax1, self.ax2, self.ax3]:
            ax.relim()
            ax.autoscale_view(True, True, True)


    def _animate(self, frame, update_func):
        """Animation function that calls the main update logic."""
        update_func(frame)
        # Add line3 to the returned artists
        return ([self.line1, self.line_rms, self.line_kurt, self.line3] + 
                self.fault_lines + self.fault_annotations)

    def run(self, update_func):
        """Starts the animation loop."""
        self.ani = animation.FuncAnimation(
            self.fig, self._animate, fargs=(update_func,), interval=200, blit=True, save_count=10
        )
        plt.show()