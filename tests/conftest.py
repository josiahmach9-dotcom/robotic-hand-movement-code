"""Pytest configuration and fixtures."""

import pytest
from unittest.mock import MagicMock, patch

# Mock pyserial before importing modules that use it
@pytest.fixture(autouse=True)
def mock_serial():
    """Mock serial module for tests without hardware."""
    with patch.dict("sys.modules", {"serial": MagicMock(), "serial.tools.list_ports": MagicMock()}):
        yield
