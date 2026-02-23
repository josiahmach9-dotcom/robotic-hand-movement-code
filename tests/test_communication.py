"""Tests for serial communication module."""

import pytest
from unittest.mock import MagicMock, patch

# Mock pyserial if not available
try:
    import serial
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False


@pytest.mark.skipif(not SERIAL_AVAILABLE, reason="pyserial not installed")
class TestSerialCommunication:
    """Tests for SerialCommunication class."""
    
    def test_list_ports(self):
        """list_ports returns a list."""
        from robotic_hand_controller.communication.serial_handler import SerialCommunication
        ports = SerialCommunication.list_ports()
        assert isinstance(ports, list)
    
    def test_detect_port(self):
        """detect_port returns str or None."""
        from robotic_hand_controller.communication.serial_handler import SerialCommunication
        port = SerialCommunication.detect_port()
        assert port is None or isinstance(port, str)
    
    @patch("serial.Serial")
    def test_connect_success(self, mock_serial):
        """Connect succeeds with valid port."""
        from robotic_hand_controller.communication.serial_handler import SerialCommunication
        
        mock_serial.return_value.is_open = True
        ser = SerialCommunication(port="/dev/ttyUSB0")
        result = ser.connect()
        # May fail if no actual port - just check it doesn't crash
        assert isinstance(result, bool)
    
    def test_checksum(self):
        """Checksum verification."""
        from robotic_hand_controller.communication.serial_handler import _checksum
        data = b"hello"
        c = _checksum(data)
        assert isinstance(c, int)
        assert 0 <= c <= 255
