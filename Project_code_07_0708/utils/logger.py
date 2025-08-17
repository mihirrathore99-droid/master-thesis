import logging
import sys
import os # <-- IMPORT THE OS MODULE
from config import LOG_FILE, LOG_LEVEL

def setup_logger():
    """
    Configures and returns a logger instance for the application.
    """
    # --- START OF ADDED CODE ---
    # Ensure the log directory exists before setting up the handler
    log_dir = os.path.dirname(LOG_FILE)
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    # --- END OF ADDED CODE ---

    # Create logger
    logger = logging.getLogger("cnc_monitor")
    logger.setLevel(LOG_LEVEL)

    # Create file handler which logs even debug messages
    fh = logging.FileHandler(LOG_FILE)
    fh.setLevel(logging.DEBUG)

    # Create console handler with a higher log level
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)

    # Create formatter and add it to the handlers
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    fh.setFormatter(formatter)
    ch.setFormatter(formatter)

    # Add the handlers to the logger
    logger.addHandler(fh)
    logger.addHandler(ch)

    return logger