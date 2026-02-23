"""Unit tests for hardware drivers."""

import pytest
from unittest.mock import MagicMock, patch

# Mock serial before imports
with patch.dict("sys.modules", {"serial": MagicMock(), "serial.tools.list_ports": MagicMock()}):
    from robotic_hand_controller.drivers.base_driver import RoboticHandDriver, JointName
    from robotic_hand_controller.drivers.generic_servo_driver import GenericServoDriver
    from robotic_hand_controller.drivers.unitree_driver import UnitreeHandDriver
    from robotic_hand_controller.drivers.tesla_driver import TeslaOptimusDriver


class TestJointName:
    """Test JointName enum."""

    def test_joint_count(self):
        """Verify we have 17 joints."""
        assert len(list(JointName)) == 17

    def test_thumb_joints(self):
        """Verify thumb joints exist."""
        assert JointName.THUMB_BASE.value == "thumb_base"
        assert JointName.THUMB_MID.value == "thumb_mid"
        assert JointName.THUMB_TIP.value == "thumb_tip"

    def test_finger_joints(self):
        """Verify all finger joints exist."""
        fingers = ["index", "middle", "ring", "pinky"]
        for f in fingers:
            assert hasattr(JointName, f"{f.upper()}_BASE")
            assert hasattr(JointName, f"{f.upper()}_MID")
            assert hasattr(JointName, f"{f.upper()}_TIP")

    def test_wrist_joints(self):
        """Verify wrist joints exist."""
        assert JointName.WRIST_ROTATE.value == "wrist_rotate"
        assert JointName.WRIST_FLEX.value == "wrist_flex"


class TestGenericServoDriver:
    """Test GenericServoDriver with mocked serial."""

    @pytest.fixture
    def driver(self):
        """Create driver with mocked serial."""
        with patch("robotic_hand_controller.drivers.generic_servo_driver.SerialCommunication") as MockSerial:
            mock_serial = MagicMock()
            mock_serial.connect.return_value = True
            mock_serial.disconnect.return_value = True
            mock_serial.is_connected = True
            mock_serial.send_ascii.return_value = True
            MockSerial.return_value = mock_serial
            d = GenericServoDriver(port="/dev/ttyUSB0")
            d._serial = mock_serial
            yield d

    def test_connect(self, driver):
        """Test connection."""
        driver._serial.connect.return_value = True
        assert driver.connect() is True
        assert driver.is_connected is True

    def test_set_joint_position(self, driver):
        """Test single joint command generation."""
        driver._connected = True
        result = driver.set_joint_position(JointName.INDEX_BASE, 45)
        assert result is True
        driver._serial.send_ascii.assert_called()
        call_args = driver._serial.send_ascii.call_args[0][0]
        assert "S" in call_args
        assert "3" in call_args  # INDEX_BASE maps to servo 3
        assert "45" in call_args

    def test_emergency_stop(self, driver):
        """Test emergency stop sends E command."""
        driver._connected = True
        result = driver.emergency_stop()
        assert result is True
        driver._serial.send_ascii.assert_called_with("E")

    def test_position_clamping(self, driver):
        """Test positions are clamped to 0-180."""
        driver._connected = True
        driver.set_joint_position(JointName.THUMB_BASE, 200)
        call_args = driver._serial.send_ascii.call_args[0][0]
        assert "180" in call_args


class TestUnitreeDriver:
    """Test UnitreeHandDriver with mocked serial."""

    @pytest.fixture
    def driver(self):
        """Create driver with mocked serial."""
        with patch("robotic_hand_controller.drivers.unitree_driver.SerialCommunication") as MockSerial:
            mock = MagicMock()
            mock.connect.return_value = True
            mock.send_json.return_value = True
            mock.read_json.return_value = {"positions": {"thumb_base": 0}}
            MockSerial.return_value = mock
            d = UnitreeHandDriver(port="/dev/ttyUSB0")
            d._serial = mock
            yield d

    def test_connect(self, driver):
        """Test Unitree connection."""
        assert driver.connect() is True
        assert driver.is_connected is True

    def test_set_joint_position_sends_json(self, driver):
        """Test JSON command format."""
        driver._connected = True
        driver.set_joint_position(JointName.THUMB_BASE, 30)
        driver._serial.send_json.assert_called()
        # send_json is called for set_positions and get_feedback - find set_positions call
        calls = driver._serial.send_json.call_args_list
        set_pos_calls = [c[0][0] for c in calls if "positions" in c[0][0]]
        assert len(set_pos_calls) >= 1
        cmd = set_pos_calls[0]
        assert "cmd" in cmd
        assert "positions" in cmd
        assert "thumb_base" in cmd["positions"]
