"""
Generic Servo Driver - For standard servo-based hands (MG996R, DS3218, etc.).
PWM protocol over serial, works with Arduino, Raspberry Pi, or other servo controllers.
"""

import time
from typing import Dict, Optional

from .base_driver import RoboticHandDriver, JointName
from ..communication.serial_handler import SerialCommunication

# Generic servo range: 0-180 degrees
SERVO_MIN = 0
SERVO_MAX = 180
MAX_SERVOS = 20


# Map JointName to servo index (0-19)
JOINT_TO_SERVO_INDEX: Dict[JointName, int] = {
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
    JointName.WRIST_ROTATE: 15,
    JointName.WRIST_FLEX: 16,
}


def _clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value to range."""
    return max(min_val, min(max_val, value))


class GenericServoDriver(RoboticHandDriver):
    """
    Driver for generic servo-based robotic hands.
    - PWM protocol over serial (Arduino/Servo library compatible)
    - Support for up to 20 servos
    - Position range 0-180 degrees
    - Speed control (10-100%)
    - Emergency stop functionality
    """

    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        speed_percent: int = 50,
    ):
        super().__init__()
        self._serial = SerialCommunication(port=port, baudrate=baudrate)
        self._speed = _clamp(speed_percent, 10, 100) / 100.0
        self._positions: Dict[JointName, float] = {}

    def connect(self, port: Optional[str] = None, baudrate: Optional[int] = None, **kwargs) -> bool:
        """Connect to servo controller via serial."""
        if port:
            self._serial.port = port
        if baudrate:
            self._serial.baudrate = baudrate

        if self._serial.connect(port or self._serial.port):
            self._connected = True
            # Initialize all servos to 90 (neutral)
            for joint in JointName:
                self._positions[joint] = 90.0
            return True
        return False

    def disconnect(self) -> bool:
        """Disconnect from servo controller."""
        self.emergency_stop()
        if self._serial.disconnect():
            self._connected = False
            return True
        return False

    def set_speed(self, speed_percent: int) -> None:
        """Set motion speed (10-100%)."""
        self._speed = _clamp(speed_percent, 10, 100) / 100.0

    def _build_command(self, servo_index: int, position: float) -> str:
        """Build command: S<index>,<position>,<speed>\n"""
        pos_int = int(_clamp(position, SERVO_MIN, SERVO_MAX))
        speed_int = int(self._speed * 100)
        return f"S{servo_index},{pos_int},{speed_int}"

    def _build_batch_command(self, positions: Dict[JointName, float]) -> str:
        """Build batch command: B<idx1>:<pos1>,<idx2>:<pos2>,...\n"""
        parts = []
        for joint, pos in positions.items():
            idx = JOINT_TO_SERVO_INDEX.get(joint)
            if idx is not None:
                pos_int = int(_clamp(pos, SERVO_MIN, SERVO_MAX))
                parts.append(f"{idx}:{pos_int}")
        return "B" + ",".join(parts)

    def set_joint_position(self, joint_name: JointName, position: float) -> bool:
        """Set single servo position."""
        idx = JOINT_TO_SERVO_INDEX.get(joint_name)
        if idx is None:
            self._logger.warning(f"Unknown joint: {joint_name}")
            return False

        pos = _clamp(position, SERVO_MIN, SERVO_MAX)
        cmd = self._build_command(idx, pos)
        if self._serial.send_ascii(cmd):
            self._positions[joint_name] = pos
            return True
        return False

    def set_multiple_positions(self, positions: Dict[JointName, float]) -> bool:
        """Batch set multiple servo positions for efficiency."""
        cmd = self._build_batch_command(positions)
        if self._serial.send_ascii(cmd):
            for joint, pos in positions.items():
                self._positions[joint] = _clamp(pos, SERVO_MIN, SERVO_MAX)
            return True
        return False

    def get_all_positions(self) -> Optional[Dict[JointName, float]]:
        """Get last known positions (generic servos typically don't report back)."""
        return dict(self._positions) if self._connected else None

    def emergency_stop(self) -> bool:
        """Send emergency stop command (E\n) to release all servos."""
        if self._serial.send_ascii("E"):
            return True
        return False
