"""
Unit tests for serial communication.
"""

import pytest
from robotic_hand_controller.communication.serial_handler import (
    SerialCommunication,
    _calculate_checksum,
)


class TestChecksum:
    def test_checksum_deterministic(self):
        data = b"hello"
        assert _calculate_checksum(data) == _calculate_checksum(data)

    def test_checksum_range(self):
        assert 0 <= _calculate_checksum(b"test") <= 255


class TestSerialCommunication:
    def test_list_ports(self):
        ports = SerialCommunication.list_ports()
        assert isinstance(ports, list)

    def test_auto_detect_port(self):
        port = SerialCommunication.auto_detect_port()
        # May be None if no ports
        assert port is None or isinstance(port, str)
