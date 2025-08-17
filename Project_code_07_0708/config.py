import os
from dotenv import load_dotenv

load_dotenv()  # Optional: for using a .env file

# OPC UA Configuration
OPCUA_SERVER_URL = os.getenv("OPCUA_SERVER_URL", "opc.tcp://192.168.0.10:4840/server/")
NODE_ID = os.getenv("NODE_ID", "ns=3;s=ifm.VSE.192.168.0.1:4840.Objects.Object01.Value")  # Placeholder, replace with actual node ID

# Data Acquisition Configuration
SAMPLING_RATE_HZ = 1000  # This is still relevant for processing
BUFFER_SIZE = 1000
POLLING_RATE_S = 0.001  # Poll every 0.001 seconds (1000 Hz)

# Baseline Configuration
BASELINE_FILE = "data/baseline_6000rpm_Raw.csv"

# Thresholds for Anomaly Detection (placeholder values)
RMS_THRESHOLD_FACTOR = 1.2
KURTOSIS_THRESHOLD_FACTOR = 1.5

# Logging Configuration
LOG_FILE = "log/monitoring.log"
LOG_LEVEL = "INFO"

