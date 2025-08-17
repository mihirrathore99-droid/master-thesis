import time
import pandas as pd
import queue
import logging
import threading
import numpy as np

# Custom module imports
from opcua_client.client import OPCUAClient
from processing.preprocessing import preprocess_data
from processing.feature_extraction import extract_features
from processing.trend_analysis import analyze_trend
from processing.frequency_analysis import perform_fft, calculate_bearing_fault_frequencies
from visualization.realtime_plot import RealtimePlot
from utils.logger import setup_logger
from config import *

# Initialize logger ONCE at the start
logger = setup_logger()

def opcua_thread_task(server_url, node_id, data_queue, stop_event):
    """
    This function runs in a separate thread. It uses the Hybrid Polling Model:
    1. A dummy subscription is created to act as a "keep-alive" signal for the server.
    2. A fast polling loop is used to reliably acquire the data.
    """
    opcua_client = OPCUAClient(server_url)
    subscription = None  # Initialize to None for the finally block
    handle = None

    try:
        opcua_client.connect()
        node = opcua_client.get_node(node_id)

        # 1. Create a dummy subscription to keep the server session from timing out.
        # We don't need a handler because we will not use its notifications.
        subscription = opcua_client.client.create_subscription(500, None) # 500ms period
        handle = subscription.subscribe_data_change(node)
        logger.info("OPC UA Hybrid Polling thread started (Subscription for keep-alive).")

        # --- Bearing Parameters (REPLACE WITH YOUR RESEARCH) ---
        BEARING_N = 8          # Example: 8 balls
        BEARING_Bd = 7.938     # Example: 7.938 mm ball diameter
        BEARING_Pd = 62.0      # Example: 62 mm pitch diameter
        BEARING_BETA = 15.0    # Example: 15 degrees contact angle
        
        # 2. Begin the reliable polling loop.
        buffer = []
        while not stop_event.is_set():
            try:
                # --- Get RPM (hardcoded for this test) ---
                # In the future, you would get this from its own OPC UA node
                current_rpm = 6000 # <-- HARDCODED RPM FOR TESTING
                
                value = node.get_value()
                buffer.append(value)

                if len(buffer) >= BUFFER_SIZE:
                    logger.info(f"Buffer full for RPM {current_rpm}. Sending for processing.")
                    
                    # Calculate fault freqs for the current RPM
                    fault_freqs = calculate_bearing_fault_frequencies(
                        current_rpm, BEARING_N, BEARING_Bd, BEARING_Pd, BEARING_BETA
                    )
                    
                    # Put everything into the queue as a single dictionary
                    data_packet = {
                        "signal": np.array(buffer),
                        "fault_freqs": fault_freqs
                    }
                    data_queue.put(data_packet)
                    buffer = []

                # Control the polling rate
                time.sleep(POLLING_RATE_S)

            except Exception as e:
                logger.warning(f"Error during OPC UA polling loop: {e}")
                time.sleep(1) # Wait a bit before retrying
    
    except Exception as e:
        logger.error(f"Failed to connect or setup OPC UA polling thread: {e}", exc_info=True)
    finally:
        try:
            # Clean up the subscription
            if subscription and handle:
                subscription.unsubscribe(handle)
                subscription.delete()
        except Exception as e:
            logger.warning(f"Could not clean up subscription: {e}")
            
        opcua_client.disconnect()
        logger.info("OPC UA Polling thread has been stopped.")


def main():
    """
    Main function to initialize the monitoring system and run the application.
    """
    logger.info("Starting CNC vibration monitoring system...")

    try:
        baseline_df = pd.read_csv(BASELINE_FILE, sep=';', decimal=',')
        baseline_features = extract_features(baseline_df['Value'].values)
        logger.info(f"Baseline features loaded: {baseline_features}")

        # Define statistical thresholds from the baseline
        baseline_mean_rms = baseline_features['rms']
        baseline_std_rms = baseline_mean_rms * 0.1 # Assume 10% std dev for this example
        rms_threshold = baseline_mean_rms + 3 * baseline_std_rms
        
        baseline_mean_kurtosis = baseline_features['kurtosis']
        baseline_std_kurtosis = np.abs(baseline_mean_kurtosis * 0.2) # Assume 20% std dev
        kurtosis_threshold = baseline_mean_kurtosis + 3 * baseline_std_kurtosis
        
        logger.info(f"Calculated Thresholds -> RMS: {rms_threshold:.2f}, Kurtosis: {kurtosis_threshold:.2f}")

    except Exception as e:
        logger.error(f"An error occurred while loading baseline data: {e}")
        return

    data_queue = queue.Queue()
    stop_opcua_thread = threading.Event()

    # Create and start the OPC UA polling thread
    opcua_thread = threading.Thread(
        target=opcua_thread_task,
        args=(OPCUA_SERVER_URL, NODE_ID, data_queue, stop_opcua_thread),
        daemon=True
    )
    opcua_thread.start()

    # Initialize plotting
    plotter = RealtimePlot(SAMPLING_RATE_HZ, BUFFER_SIZE)

    def update_plot(frame):
        """Function called by FuncAnimation to update the plot with new data."""
        try:
            # Get the entire data packet from the queue
            data_packet = data_queue.get_nowait()
            live_data = data_packet["signal"]
            fault_freqs = data_packet["fault_freqs"]
            
            # Process the data
            processed_data = preprocess_data(live_data, SAMPLING_RATE_HZ)
            live_features = extract_features(processed_data)
            freqs, mags = perform_fft(processed_data, SAMPLING_RATE_HZ)

            # Analyze and log if features are valid
            if not np.isnan(live_features['rms']):
                comparison_results = analyze_trend(live_features, baseline_features, rms_threshold, kurtosis_threshold)
                logger.info(f"Trend Analysis: {comparison_results}")
                logger.info(f"Live Features: {live_features}")
            else:
                logger.warning("Skipping analysis due to invalid features (NaN).")

            # Update the plot with all data
            plotter.update(processed_data, live_features, freqs, mags, fault_freqs)
            
        except queue.Empty:
            # This is normal; it means no new data buffer is ready yet
            pass
        except Exception as e:
            logger.error(f"An error occurred during plot update: {e}", exc_info=True)

    try:
        # Start the blocking plot window
        plotter.run(update_func=update_plot)
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received, shutting down.")
    finally:
        # Cleanly stop the background thread
        logger.info("Signaling OPC UA thread to stop...")
        stop_opcua_thread.set()
        opcua_thread.join(timeout=2) # Wait up to 2 seconds for the thread to finish
        logger.info("Application shutdown complete.")


if __name__ == "__main__":
    main()