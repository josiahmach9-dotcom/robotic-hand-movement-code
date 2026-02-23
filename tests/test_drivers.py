"""
Unit tests for hardware drivers.
"""

import pytest
from unittest.mock import MagicMock, patch

from robotic_hand_controller.drivers.base_driver import (
    JointName,
    HandStatus,
    RoboticHandDriver,
)
from robotic_hand_controller.drivers.generic_servo_driver import GenericServoDriver
from robotic_hand_controller.drivers.unitree_driver import UnitreeHandDriver
from robotic_hand_controller.gestures import HandGestures


class TestJointName:
    def test_joint_count(self):
        assert len(JointName) == 17

    def test_thumb_joints(self):
        assert JointName.THUMB_BASE.value == "thumb_base"
        assert JointName.THUMB_MID.value == "thumb_mid"
        assert JointName.THUMB_TIP.value == "thumb_tip"


class TestGenericServoDriver:
    @patch("robotic_hand_controller.drivers.generic_servo_driver.SerialCommunication")
    def test_connect_success(self, mock_serial_class):
        mock_serial = MagicMock()
        mock_serial.connect.return_value = True
        mock_serial.is_connected = True
        mock_serial_class.return_value = mock_serial

        driver = GenericServoDriver(port="/dev/ttyUSB0")
        assert driver.connect()
        assert driver.status == HandStatus.CONNECTED

    @patch("robotic_hand_controller.drivers.generic_servo_driver.SerialCommunication")
    def test_set_joint_position(self, mock_serial_class):
        mock_serial = MagicMock()
        mock_serial.connect.return_value = True
        mock_serial.is_connected = True
        mock_serial.write_binary.return_value = True
        mock_serial_class.return_value = mock_serial

        driver = GenericServoDriver(port="/dev/ttyUSB0")
        driver.connect()
        result = driver.set_joint_position(JointName.INDEX_BASE, 45.0)
        assert result is True
        mock_serial.write_binary.assert_called()

    @patch("robotic_hand_controller.drivers.generic_servo_driver.SerialCommunication")
    def test_emergency_stop(self, mock_serial_class):
        mock_serial = MagicMock()
        mock_serial.connect.return_value = True
        mock_serial.is_connected = True
        mock_serial.write_binary.return_value = True
        mock_serial_class.return_value = mock_serial

        driver = GenericServoDriver(port="/dev/ttyUSB0")
        driver.connect()
        assert driver.emergency_stop()
        assert driver.status == HandStatus.EMERGENCY_STOP


class TestUnitreeDriver:
    @patch("robotic_hand_controller.drivers.unitree_driver.SerialCommunication")
    def test_connect_success(self, mock_serial_class):
        mock_serial = MagicMock()
        mock_serial.connect.return_value = True
        mock_serial.is_connected = True
        mock_serial.send_command.return_value = {"ok": True, "positions": {}}
        mock_serial_class.return_value = mock_serial

        driver = UnitreeHandDriver(port="/dev/ttyUSB0")
        assert driver.connect()
        assert driver.status == HandStatus.CONNECTED
