"""
Pytest configuration and fixtures.
"""

import sys
import pytest
from unittest.mock import MagicMock

# Mock serial before any driver/communication imports
_serial_mock = MagicMock()
_serial_mock.tools.list_ports.comports.return_value = []
_serial_mock.Serial = MagicMock()
sys.modules["serial"] = _serial_mock
sys.modules["serial.tools"] = _serial_mock.tools
sys.modules["serial.tools.list_ports"] = _serial_mock.tools.list_ports


@pytest.fixture
def mock_serial():
    """Mock SerialCommunication that doesn't require real hardware."""
    mock = MagicMock()
    mock.is_connected = True
    mock.connect.return_value = True
    mock.disconnect.return_value = True
    mock.write_ascii.return_value = True
    mock.write_binary.return_value = True
    mock.send_command.return_value = {"ok": True}
    return mock


@pytest.fixture
def mock_config():
    """Mock ConfigManager."""
    mock = MagicMock()
    mock.serial_port = "/dev/ttyUSB0"
    mock.baudrate = 115200
    mock.default_speed = 50
    mock.hold_time = 1.0
    mock.interpolation_steps = 10
    return mock
