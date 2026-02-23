"""
Generic Servo Driver - Standard PWM servo-based robotic hands.

Supports MG996R, DS3218, and similar servos via Arduino/Raspberry Pi.
Protocol: PWM over serial, up to 20 servos, 0-180 degree range.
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


# Generic servo range
SERVO_MIN = 0
SERVO_MAX = 180


class GenericServoDriver(RoboticHandDriver):
    """
    Generic servo driver for Arduino, Raspberry Pi, or other PWM controllers.
    
    Supports up to 20 servos with position range 0-180 degrees.
    Speed control 10-100% for smooth motion.
    """
    
    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        timeout: float = 0.5,
        num_servos: int = 20,
        speed: int = 50,
        logger: Optional[logging.Logger] = None,
    ):
        super().__init__(logger)
        self._port = port
        self._baudrate = baudrate
        self._timeout = timeout
        self._num_servos = min(num_servos, 20)
        self._speed = max(10, min(100, speed))
        self._serial: Optional[SerialCommunication] = None
        self._servo_map: Dict[str, int] = self._build_servo_map()
        self._last_positions: Dict[str, float] = {j: 0.0 for j in ALL_JOINT_NAMES}
    
    def _build_servo_map(self) -> Dict[str, int]:
        """Map joint names to servo indices (0-19)."""
        return {name: i for i, name in enumerate(ALL_JOINT_NAMES[: self._num_servos])}
    
    def connect(self) -> bool:
        """Establish serial connection to servo controller."""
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
        
        # Initialize servos
        self._send_command({"cmd": "init", "servos": self._num_servos})
        time.sleep(0.1)
        
        self._status = DriverStatus.CONNECTED
        self._logger.info("Generic servo driver connected")
        return True
    
    def disconnect(self) -> None:
        """Close connection."""
        if self._serial:
            self._serial.disconnect()
            self._serial = None
        self._status = DriverStatus.DISCONNECTED
    
    def set_speed(self, speed: int) -> None:
        """Set motion speed 10-100%."""
        self._speed = max(10, min(100, speed))
    
    def _clamp_position(self, position: float) -> float:
        """Clamp to 0-180 degree range."""
        return max(SERVO_MIN, min(SERVO_MAX, position))
    
    def _send_command(self, cmd: dict) -> bool:
        """Send JSON command over serial."""
        if not self._serial or not self._serial.is_connected:
            return False
        return self._serial.write_json(cmd)
    
    def set_joint_position(self, joint_name: str, position: float) -> bool:
        """Set single servo position."""
        if self._status == DriverStatus.EMERGENCY_STOP:
            return False
        
        if joint_name not in self._servo_map:
            self._logger.warning(f"Unknown joint: {joint_name}")
            return False
        
        pos = round(self._clamp_position(position))
        servo_id = self._servo_map[joint_name]
        cmd = {
            "cmd": "set_servo",
            "id": servo_id,
            "position": pos,
            "speed": self._speed,
        }
        success = self._send_command(cmd)
        if success:
            self._last_positions[joint_name] = pos
        return success
    
    def set_positions(self, positions: Dict[str, float]) -> bool:
        """Batch set multiple servos for coordinated motion."""
        if self._status == DriverStatus.EMERGENCY_STOP:
            return False
        
        updates = []
        for joint_name, position in positions.items():
            if joint_name in self._servo_map:
                pos = round(self._clamp_position(position))
                updates.append({"id": self._servo_map[joint_name], "position": pos})
                self._last_positions[joint_name] = pos
        
        if not updates:
            return True
        
        cmd = {"cmd": "set_servos", "servos": updates, "speed": self._speed}
        return self._send_command(cmd)
    
    def get_all_positions(self) -> Optional[Dict[str, float]]:
        """Read positions - may not be supported by all controllers."""
        if not self._serial or not self._serial.is_connected:
            return None
        
        if not self._send_command({"cmd": "get_positions"}):
            return None
        
        time.sleep(0.05)
        response = self._serial.read_json()
        if response and "positions" in response:
            for i, pos in enumerate(response["positions"]):
                if i < len(ALL_JOINT_NAMES):
                    self._last_positions[ALL_JOINT_NAMES[i]] = float(pos)
            return self._last_positions.copy()
        
        return self._last_positions.copy()
    
    def emergency_stop(self) -> None:
        """Halt all servos and release torque."""
        self._status = DriverStatus.EMERGENCY_STOP
        self._send_command({"cmd": "emergency_stop"})
        self._logger.warning("Emergency stop activated")
