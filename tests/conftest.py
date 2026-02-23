"""Pytest configuration and fixtures for robotic hand controller tests."""

import pytest
from unittest.mock import MagicMock


@pytest.fixture
def mock_serial():
    """Mock serial communication for testing without hardware."""
    mock = MagicMock()
    mock.is_connected = True
    mock.write_json.return_value = True
    mock.read_json.return_value = {"positions": [0.0] * 17}
    mock.connect.return_value = True
    mock.disconnect.return_value = None
    return mock


@pytest.fixture
def mock_driver():
    """Mock robotic hand driver."""
    from robotic_hand_controller.drivers.base_driver import DriverStatus
    
    driver = MagicMock()
    driver.is_connected = True
    driver.status = DriverStatus.CONNECTED
    driver.connect.return_value = True
    driver.disconnect.return_value = None
    driver.set_joint_position.return_value = True
    driver.set_positions.return_value = True
    driver.get_all_positions.return_value = {f"joint_{i}": 0.0 for i in range(17)}
    driver.emergency_stop.return_value = None
    return driver
