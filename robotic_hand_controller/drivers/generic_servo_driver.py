"""
Generic servo driver for standard servo-based robotic hands.
Supports MG996R, DS3218, and similar servos via PWM/serial.
Works with Arduino, Raspberry Pi, or other servo controllers.
"""

import logging
import struct
import time
from typing import Dict, Optional

from robotic_hand_controller.drivers.base_driver import (
    RoboticHandDriver,
    JointName,
    HandStatus,
)
from robotic_hand_controller.communication.serial_handler import SerialCommunication


# Map JointName to servo index (0-19 for up to 20 servos)
JOINT_TO_SERVO: Dict[JointName, int] = {
    JointName.THUMB_BASE: 0,
    JointName.THUMB_MID: 1,
    JointName.THUMB_TIP: 2,
    JointName.INDEX_BASE: 3,
    JointName.INDEX_MID: 4,
    JointName.INDEX_TIP: 5,
    JointName.MIDDLE_BASE: 6,
    JointName.MIDDLE_MID: 7,
    JointName.MIDDLE_TIP: 8,
    JointName.RING_BASE: 9,
    JointName.RING_MID: 10,
    JointName.RING_TIP: 11,
    JointName.PINKY_BASE: 12,
    JointName.PINKY_MID: 13,
    JointName.PINKY_TIP: 14,
    JointName.WRIST_PITCH: 15,
    JointName.WRIST_ROLL: 16,
}

# Generic servo range: 0-180 degrees
SERVO_MIN = 0
SERVO_MAX = 180


def _clamp_servo(position: float) -> int:
    """Clamp to 0-180 and convert to int."""
    return int(max(SERVO_MIN, min(SERVO_MAX, round(position))))


class GenericServoDriver(RoboticHandDriver):
    """
    Driver for generic servo-based robotic hands.
    PWM protocol over serial. Supports up to 20 servos.
    Speed control 10-100%, emergency stop.
    """

    # Protocol: binary packets
    # CMD_SET_POSITION = 0x01: [cmd, servo_id, position_byte]
    # CMD_SET_SPEED = 0x02: [cmd, speed_percent]
    # CMD_EMERGENCY_STOP = 0xFF
    # CMD_GET_POSITIONS = 0x03: request, response: [0x03, pos0, pos1, ...]
    CMD_SET_POSITION = 0x01
    CMD_SET_SPEED = 0x02
    CMD_GET_POSITIONS = 0x03
    CMD_EMERGENCY_STOP = 0xFF

    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        timeout: float = 0.5,
        speed_percent: int = 50,
        logger: Optional[logging.Logger] = None,
    ):
        super().__init__(logger=logger)
        self._serial = SerialCommunication(
            port=port,
            baudrate=baudrate,
            timeout=timeout,
            logger=logger,
        )
        self._port = port
        self._baudrate = baudrate
        self._speed_percent = max(10, min(100, speed_percent))
        self._cached_positions: Dict[JointName, float] = {}
        self._emergency_stopped = False

    def connect(self, port: Optional[str] = None, baudrate: Optional[int] = None, **kwargs) -> bool:
        """Connect to servo controller."""
        self._set_status(HandStatus.CONNECTING)
        port = port or self._port
        baudrate = baudrate or self._baudrate
        if self._serial.connect(port=port, baudrate=baudrate, **kwargs):
            self._set_status(HandStatus.CONNECTED)
            self._emergency_stopped = False
            self._set_speed(self._speed_percent)
            return True
        self._set_status(HandStatus.ERROR, "Connection failed")
        return False

    def disconnect(self) -> bool:
        """Disconnect from servo controller."""
        success = self._serial.disconnect()
        self._set_status(HandStatus.DISCONNECTED)
        self._cached_positions.clear()
        return success

    def set_speed(self, speed_percent: int) -> None:
        """Set motion speed 10-100%."""
        self._speed_percent = max(10, min(100, speed_percent))
        if self.is_connected:
            self._set_speed(self._speed_percent)

    def _set_speed(self, speed_percent: int) -> bool:
        """Send speed command to controller."""
        data = struct.pack("BB", self.CMD_SET_SPEED, speed_percent)
        return self._serial.write_binary(data, with_checksum=True)

    def set_joint_position(self, joint: JointName, position: float) -> bool:
        """Set single servo position (0-180 degrees)."""
        if self._emergency_stopped:
            self._logger.warning("Emergency stop active")
            return False
        servo_id = JOINT_TO_SERVO.get(joint)
        if servo_id is None:
            return False
        pos_byte = _clamp_servo(position)
        data = struct.pack("BBB", self.CMD_SET_POSITION, servo_id, pos_byte)
        if self._serial.write_binary(data, with_checksum=True):
            self._cached_positions[joint] = float(pos_byte)
            return True
        return False

    def set_positions(self, positions: Dict[JointName, float]) -> bool:
        """Batch set positions - sends multiple commands for compatibility."""
        success = True
        for joint, pos in positions.items():
            if not self.set_joint_position(joint, pos):
                success = False
            time.sleep(0.01)  # Small delay to avoid flooding
        return success

    def get_all_positions(self) -> Optional[Dict[JointName, float]]:
        """Get cached positions. Generic controllers often don't support feedback."""
        if self._cached_positions:
            return dict(self._cached_positions)
        # Return default open hand (all extended) if no cache
        return {j: 0.0 for j in JOINT_TO_SERVO}

    def emergency_stop(self) -> bool:
        """Immediately stop all servos."""
        self._emergency_stopped = True
        self._set_status(HandStatus.EMERGENCY_STOP)
        data = bytes([self.CMD_EMERGENCY_STOP])
        return self._serial.write_binary(data, with_checksum=True)
