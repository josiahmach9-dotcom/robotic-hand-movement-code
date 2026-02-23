"""Unit tests for serial communication."""

import pytest
from unittest.mock import MagicMock, patch

# Mock pyserial
mock_serial = MagicMock()
mock_serial.Serial = MagicMock()
mock_serial.tools.list_ports.comports.return_value = []

with patch.dict("sys.modules", {"serial": mock_serial, "serial.tools.list_ports": MagicMock()}):
    from robotic_hand_controller.communication.serial_handler import (
        SerialCommunication,
        _calculate_checksum,
    )


class TestChecksum:
    """Test checksum calculation."""

    def test_checksum_simple(self):
        """Verify checksum is deterministic."""
        data = b"hello"
        c1 = _calculate_checksum(data)
        c2 = _calculate_checksum(data)
        assert c1 == c2

    def test_checksum_different_data(self):
        """Different data should produce different checksums."""
        c1 = _calculate_checksum(b"abc")
        c2 = _calculate_checksum(b"abd")
        assert c1 != c2


class TestSerialCommunication:
    """Test SerialCommunication with mocked pyserial."""

    def test_list_ports_empty(self):
        """List ports when none available."""
        with patch("serial.tools.list_ports.comports", return_value=[]):
            # Need to reimport to get the mocked version
            from robotic_hand_controller.communication import serial_handler
            ports = serial_handler.SerialCommunication.list_available_ports()
            assert isinstance(ports, list)

    def test_detect_port_no_ports(self):
        """Detect returns None when no ports."""
        with patch.object(SerialCommunication, "list_available_ports", return_value=[]):
            result = SerialCommunication.detect_port()
            assert result is None

    def test_detect_port_with_ports(self):
        """Detect returns first port when available."""
        with patch.object(
            SerialCommunication,
            "list_available_ports",
            return_value=[{"port": "/dev/ttyUSB0", "description": "USB", "manufacturer": "FTDI"}],
        ):
            result = SerialCommunication.detect_port()
            assert result == "/dev/ttyUSB0"
