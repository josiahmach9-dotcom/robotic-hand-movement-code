"""
Unitree Hand Driver - Connects via USB serial to Unitree robotic hand.
Uses JSON-based command protocol with position ranges and safety limits.
"""

import json
import time
from typing import Dict, Optional

from .base_driver import RoboticHandDriver, JointName
from ..communication.serial_handler import SerialCommunication

# Unitree position ranges (degrees)
THUMB_RANGE = (-30, 45)
FINGER_RANGE = (0, 90)
WRIST_RANGE = (-45, 45)


def _clamp(value: float, min_val: float, max_val: float) -> float:
    """Clamp value to range."""
    return max(min_val, min(max_val, value))


class UnitreeHandDriver(RoboticHandDriver):
    """
    Driver for Unitree robotic hand.
    - JSON-based command protocol over USB serial
    - Thumb: -30 to 45°, Fingers: 0 to 90°
    - Built-in safety limits and real-time feedback
    """

    def __init__(self, port: Optional[str] = None, baudrate: int = 115200):
        super().__init__()
        self._serial = SerialCommunication(port=port, baudrate=baudrate)
        self._feedback_interval = 0.02  # 50Hz feedback
        self._last_feedback: Optional[Dict[JointName, float]] = None

    def connect(self, port: Optional[str] = None, baudrate: Optional[int] = None, **kwargs) -> bool:
        """Connect to Unitree hand via USB serial."""
        if port:
            self._serial.port = port
        if baudrate:
            self._serial.baudrate = baudrate

        if self._serial.connect(port or self._serial.port):
            self._connected = True
            # Request initial feedback
            self._read_feedback()
            return True
        return False

    def disconnect(self) -> bool:
        """Disconnect from Unitree hand."""
        self.emergency_stop()
        if self._serial.disconnect():
            self._connected = False
            return True
        return False

    def _build_command(self, positions: Dict[str, float]) -> dict:
        """Build JSON command for Unitree protocol."""
        return {
            "cmd": "set_positions",
            "positions": positions,
            "timestamp": time.time(),
        }

    def _positions_to_unitree(self, positions: Dict[JointName, float]) -> Dict[str, float]:
        """Convert joint names to Unitree format and apply safety limits."""
        result = {}
        for joint, pos in positions.items():
            name = joint.value
            if "thumb" in name:
                result[name] = _clamp(pos, THUMB_RANGE[0], THUMB_RANGE[1])
            elif "wrist" in name:
                result[name] = _clamp(pos, WRIST_RANGE[0], WRIST_RANGE[1])
            else:
                result[name] = _clamp(pos, FINGER_RANGE[0], FINGER_RANGE[1])
        return result

    def set_joint_position(self, joint_name: JointName, position: float) -> bool:
        """Set single joint position with safety limits."""
        positions = self._positions_to_unitree({joint_name: position})
        cmd = self._build_command(positions)
        if self._serial.send_json(cmd):
            self._read_feedback()
            return True
        return False

    def set_multiple_positions(self, positions: Dict[JointName, float]) -> bool:
        """Set multiple positions in single command (batch for efficiency)."""
        unitree_pos = self._positions_to_unitree(positions)
        cmd = self._build_command(unitree_pos)
        if self._serial.send_json(cmd):
            self._read_feedback()
            return True
        return False

    def _read_feedback(self) -> Optional[Dict[JointName, float]]:
        """Read real-time feedback from hand."""
        # Send feedback request
        self._serial.send_json({"cmd": "get_feedback"})
        response = self._serial.read_json(timeout=0.1)
        if response and "positions" in response:
            self._last_feedback = {}
            for name, pos in response["positions"].items():
                try:
                    joint = JointName(name)
                    self._last_feedback[joint] = float(pos)
                except ValueError:
                    pass
            return self._last_feedback
        return self._last_feedback

    def get_all_positions(self) -> Optional[Dict[JointName, float]]:
        """Get current positions from feedback."""
        return self._read_feedback()

    def emergency_stop(self) -> bool:
        """Immediately stop all motion."""
        cmd = {"cmd": "emergency_stop", "timestamp": time.time()}
        if self._serial.send_json(cmd):
            self._connected = False
            return True
        return False
