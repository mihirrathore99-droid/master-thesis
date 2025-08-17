# In opcua_client/client.py

from opcua import Client
import logging

logger = logging.getLogger("cnc_monitor")

class OPCUAClient:
    """A simple wrapper for the OPC UA client to manage connection."""

    def __init__(self, server_url):
        self.client = Client(server_url)
        self._is_connected = False

    def connect(self):
        self.client.connect()
        self._is_connected = True
        logger.info(f"Connected to OPC UA server at {self.client.server_url.geturl()}")

    def disconnect(self):
        if self._is_connected:
            self.client.disconnect()
            self._is_connected = False
            logger.info("Disconnected from OPC UA server.")

    def get_node(self, node_id):
        return self.client.get_node(node_id)

    def is_connected(self):
        return self._is_connected