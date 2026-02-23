"""
Unitree Hand Driver - USB serial connection to Unitree robotic hand.

Uses JSON-based command protocol with position ranges:
- Thumb: -30 to 45 degrees
- Fingers: 0 to 90 degrees
"""

import json
import logging
import time
from typing import Dict, Optional

from .base_driver import ALL_JOINT_NAMES, DriverStatus, RoboticHandDriver

try:
    from ..communication.serial_handler import SerialCommunication
except ImportError:
    SerialCommunication = None


# Unitree position limits (degrees)
THUMB_MIN, THUMB_MAX = -30, 45
FINGER_MIN, FINGER_MAX = 0, 90
WRIST_MIN, WRIST_MAX = -45, 45


def _clamp_thumb(value: float) -> float:
    return max(THUMB_MIN, min(THUMB_MAX, value))


def _clamp_finger(value: float) -> float:
    return max(FINGER_MIN, min(FINGER_MAX, value))


def _clamp_wrist(value: float) -> float:
    return max(WRIST_MIN, min(WRIST_MAX, value))


class UnitreeHandDriver(RoboticHandDriver):
    """
    Unitree robotic hand driver with JSON protocol over USB serial.
    
    Production-ready with full error handling and real-time feedback.
    """
    
    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        timeout: float = 0.5,
        logger: Optional[logging.Logger] = None,
    ):
        super().__init__(logger)
        self._port = port
        self._baudrate = baudrate
        self._timeout = timeout
        self._serial: Optional[SerialCommunication] = None
        self._last_positions: Dict[str, float] = {j: 0.0 for j in ALL_JOINT_NAMES}
    
    def connect(self) -> bool:
        """Establish USB serial connection to Unitree hand."""
        if SerialCommunication is None:
            self._logger.error("Serial communication module not available")
            self._status = DriverStatus.ERROR
            return False
        
        self._status = DriverStatus.CONNECTING
        self._serial = SerialCommunication(
            port=self._port,
            baudrate=self._baudrate,
            timeout=self._timeout,
            logger=self._logger,
        )
        
        if not self._serial.connect():
            self._status = DriverStatus.ERROR
            return False
        
        # Send init command
        if not self._send_command({"cmd": "init", "mode": "position"}):
            self._logger.warning("Init command may have failed")
        
        self._status = DriverStatus.CONNECTED
        self._logger.info("Unitree hand connected")
        return True
    
    def disconnect(self) -> None:
        """Close connection."""
        if self._serial:
            self._serial.disconnect()
            self._serial = None
        self._status = DriverStatus.DISCONNECTED
    
    def _clamp_position(self, joint_name: str, position: float) -> float:
        """Apply safety limits based on joint type."""
        if "thumb" in joint_name:
            return _clamp_thumb(position)
        if "wrist" in joint_name:
            return _clamp_wrist(position)
        return _clamp_finger(position)
    
    def _send_command(self, cmd: dict) -> bool:
        """Send JSON command to hand."""
        if not self._serial or not self._serial.is_connected:
            return False
        return self._serial.write_json(cmd)
    
    def set_joint_position(self, joint_name: str, position: float) -> bool:
        """Set single joint with safety limits."""
        if self._status == DriverStatus.EMERGENCY_STOP:
            return False
        
        pos = self._clamp_position(joint_name, position)
        cmd = {"cmd": "set_joint", "joint": joint_name, "position": pos}
        success = self._send_command(cmd)
        if success:
            self._last_positions[joint_name] = pos
        return success
    
    def set_positions(self, positions: Dict[str, float]) -> bool:
        """Batch set multiple joints (Unitree supports this natively)."""
        if self._status == DriverStatus.EMERGENCY_STOP:
            return False
        
        clamped = {
            j: self._clamp_position(j, p)
            for j, p in positions.items()
            if j in ALL_JOINT_NAMES
        }
        cmd = {"cmd": "set_positions", "positions": clamped}
        success = self._send_command(cmd)
        if success:
            self._last_positions.update(clamped)
        return success
    
    def get_all_positions(self) -> Optional[Dict[str, float]]:
        """Read current positions via feedback request."""
        if not self._serial or not self._serial.is_connected:
            return None
        
        if not self._send_command({"cmd": "get_positions"}):
            return None
        
        time.sleep(0.02)  # Allow response time
        response = self._serial.read_json()
        if response and "positions" in response:
            self._last_positions.update(response["positions"])
            return self._last_positions.copy()
        
        # Fallback to last known positions
        return self._last_positions.copy()
    
    def emergency_stop(self) -> None:
        """Immediately halt all motion."""
        self._status = DriverStatus.EMERGENCY_STOP
        self._send_command({"cmd": "emergency_stop"})
        self._logger.warning("Emergency stop activated")
