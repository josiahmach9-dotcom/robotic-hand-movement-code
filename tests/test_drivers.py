"""Unit tests for hardware drivers."""

import pytest
from unittest.mock import MagicMock, patch

from robotic_hand_controller.drivers.base_driver import (
    RoboticHandDriver,
    DriverStatus,
    JointName,
    ALL_JOINT_NAMES,
)
from robotic_hand_controller.drivers.generic_servo_driver import GenericServoDriver
from robotic_hand_controller.drivers.unitree_driver import UnitreeHandDriver
from robotic_hand_controller.drivers.tesla_driver import TeslaOptimusDriver


class TestBaseDriver:
    """Tests for abstract base driver (via concrete implementation)."""
    
    def test_joint_names(self):
        """Verify all 17 joints are defined."""
        assert len(ALL_JOINT_NAMES) == 17
        assert "thumb_base" in ALL_JOINT_NAMES
        assert "wrist_pitch" in ALL_JOINT_NAMES
    
    def test_joint_name_enum(self):
        """Verify JointName enum values."""
        assert JointName.THUMB_BASE.value == "thumb_base"
        assert JointName.WRIST_ROLL.value == "wrist_roll"


class TestGenericServoDriver:
    """Tests for GenericServoDriver."""
    
    @patch("robotic_hand_controller.drivers.generic_servo_driver.SerialCommunication")
    def test_connect(self, mock_serial_class):
        """Test connection establishes successfully."""
        mock_serial = MagicMock()
        mock_serial.connect.return_value = True
        mock_serial.is_connected = True
        mock_serial_class.return_value = mock_serial
        
        driver = GenericServoDriver(port="/dev/ttyUSB0")
        assert driver.connect() is True
        assert driver.is_connected
        assert driver.status == DriverStatus.CONNECTED
    
    @patch("robotic_hand_controller.drivers.generic_servo_driver.SerialCommunication")
    def test_set_joint_position(self, mock_serial_class):
        """Test single joint position command."""
        mock_serial = MagicMock()
        mock_serial.connect.return_value = True
        mock_serial.is_connected = True
        mock_serial.write_json.return_value = True
        mock_serial_class.return_value = mock_serial
        
        driver = GenericServoDriver(port="/dev/ttyUSB0")
        driver.connect()
        
        result = driver.set_joint_position("thumb_base", 45.0)
        assert result is True
        call_args = mock_serial.write_json.call_args[0][0]
        assert call_args["cmd"] == "set_servo"
        assert call_args["position"] == 45
    
    @patch("robotic_hand_controller.drivers.generic_servo_driver.SerialCommunication")
    def test_emergency_stop(self, mock_serial_class):
        """Test emergency stop sets correct status."""
        mock_serial = MagicMock()
        mock_serial.connect.return_value = True
        mock_serial.is_connected = True
        mock_serial_class.return_value = mock_serial
        
        driver = GenericServoDriver(port="/dev/ttyUSB0")
        driver.connect()
        driver.emergency_stop()
        
        assert driver.status == DriverStatus.EMERGENCY_STOP


class TestUnitreeDriver:
    """Tests for UnitreeHandDriver."""
    
    @patch("robotic_hand_controller.drivers.unitree_driver.SerialCommunication")
    def test_position_clamping(self, mock_serial_class):
        """Test thumb and finger position limits."""
        mock_serial = MagicMock()
        mock_serial.connect.return_value = True
        mock_serial.is_connected = True
        mock_serial.write_json.return_value = True
        mock_serial_class.return_value = mock_serial
        
        driver = UnitreeHandDriver(port="/dev/ttyUSB0")
        driver.connect()
        
        # Thumb should be clamped to -30 to 45
        driver.set_joint_position("thumb_base", 100)
        call_args = mock_serial.write_json.call_args[0][0]
        assert call_args["position"] == 45
        
        driver.set_joint_position("thumb_base", -50)
        call_args = mock_serial.write_json.call_args[0][0]
        assert call_args["position"] == -30


class TestTeslaDriver:
    """Tests for TeslaOptimusDriver."""
    
    @patch("robotic_hand_controller.drivers.tesla_driver.GenericServoDriver")
    def test_fallback_connection(self, mock_generic_class):
        """Test Tesla falls back to generic driver when API unavailable."""
        mock_driver = MagicMock()
        mock_driver.connect.return_value = True
        mock_driver.is_connected = True
        mock_driver.set_joint_position.return_value = True
        mock_generic_class.return_value = mock_driver
        
        driver = TeslaOptimusDriver(port="/dev/ttyUSB0", use_fallback=True)
        result = driver.connect()
        
        assert result is True
        mock_driver.connect.assert_called_once()
