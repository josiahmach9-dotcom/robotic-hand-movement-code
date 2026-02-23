"""
Unitree robotic hand driver.
Connects via USB serial using JSON-based command protocol.
"""

import json
import logging
import time
from typing import Dict, Optional, Any

from robotic_hand_controller.drivers.base_driver import (
    RoboticHandDriver,
    JointName,
    HandStatus,
)
from robotic_hand_controller.communication.serial_handler import SerialCommunication


# Unitree position ranges: thumb (-30 to 45°), fingers (0 to 90°)
UNITREE_LIMITS = {
    JointName.THUMB_BASE: (-30, 45),
    JointName.THUMB_MID: (-30, 45),
    JointName.THUMB_TIP: (-30, 45),
    JointName.INDEX_BASE: (0, 90),
    JointName.INDEX_MID: (0, 90),
    JointName.INDEX_TIP: (0, 90),
    JointName.MIDDLE_BASE: (0, 90),
    JointName.MIDDLE_MID: (0, 90),
    JointName.MIDDLE_TIP: (0, 90),
    JointName.RING_BASE: (0, 90),
    JointName.RING_MID: (0, 90),
    JointName.RING_TIP: (0, 90),
    JointName.PINKY_BASE: (0, 90),
    JointName.PINKY_MID: (0, 90),
    JointName.PINKY_TIP: (0, 90),
    JointName.WRIST_PITCH: (-45, 45),
    JointName.WRIST_ROLL: (-45, 45),
}


def _clamp_position(joint: JointName, position: float) -> float:
    """Clamp position to Unitree safety limits."""
    limits = UNITREE_LIMITS.get(joint, (0, 90))
    return max(limits[0], min(limits[1], position))


class UnitreeHandDriver(RoboticHandDriver):
    """
    Driver for Unitree robotic hand.
    Uses JSON protocol over USB serial.
    Production-ready with full error handling and real-time feedback.
    """

    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        timeout: float = 0.5,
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
        self._cached_positions: Optional[Dict[JointName, float]] = None

    def connect(self, port: Optional[str] = None, baudrate: Optional[int] = None, **kwargs) -> bool:
        """Establish USB serial connection to Unitree hand."""
        self._set_status(HandStatus.CONNECTING)
        port = port or self._port
        baudrate = baudrate or self._baudrate
        if self._serial.connect(port=port, baudrate=baudrate, **kwargs):
            self._set_status(HandStatus.CONNECTED)
            # Request initial state
            self._refresh_positions()
            return True
        self._set_status(HandStatus.ERROR, "Connection failed")
        return False

    def disconnect(self) -> bool:
        """Safely disconnect from Unitree hand."""
        success = self._serial.disconnect()
        self._set_status(HandStatus.DISCONNECTED)
        self._cached_positions = None
        return success

    def _build_joint_dict(self, positions: Dict[JointName, float]) -> Dict[str, float]:
        """Convert JointName enum keys to string keys for JSON."""
        return {j.value: p for j, p in positions.items()}

    def _parse_positions(self, data: dict) -> Optional[Dict[JointName, float]]:
        """Parse JSON response to joint positions."""
        result = {}
        for name, pos in data.items():
            try:
                jn = JointName(name)
                result[jn] = float(pos)
            except (ValueError, KeyError):
                continue
        return result if result else None

    def _send_command(self, cmd: str, params: Optional[dict] = None) -> Optional[dict]:
        """Send JSON command and get response."""
        msg = {"cmd": cmd}
        if params:
            msg["params"] = params
        return self._serial.send_command(msg, expect_response=True)

    def _refresh_positions(self) -> bool:
        """Request and cache current positions from hardware."""
        resp = self._send_command("get_positions")
        if resp and "positions" in resp:
            self._cached_positions = self._parse_positions(resp["positions"])
            return self._cached_positions is not None
        return False

    def set_joint_position(self, joint: JointName, position: float) -> bool:
        """Set single joint with safety limits."""
        if self._status == HandStatus.EMERGENCY_STOP:
            self._logger.warning("Emergency stop active, ignoring command")
            return False
        position = _clamp_position(joint, position)
        resp = self._send_command("set_joint", {"joint": joint.value, "position": position})
        if resp and resp.get("ok"):
            if self._cached_positions:
                self._cached_positions[joint] = position
            return True
        self._logger.warning(f"set_joint failed for {joint.value}: {resp}")
        return False

    def set_positions(self, positions: Dict[JointName, float]) -> bool:
        """Batch set multiple joints (Unitree supports this natively)."""
        if self._status == HandStatus.EMERGENCY_STOP:
            return False
        clamped = {j: _clamp_position(j, p) for j, p in positions.items()}
        params = {"positions": self._build_joint_dict(clamped)}
        resp = self._send_command("set_positions", params)
        if resp and resp.get("ok"):
            if self._cached_positions:
                self._cached_positions.update(clamped)
            return True
        return super().set_positions(positions)  # Fallback to individual

    def get_all_positions(self) -> Optional[Dict[JointName, float]]:
        """Get current positions with real-time feedback."""
        if self._refresh_positions():
            return self._cached_positions.copy()
        return self._cached_positions.copy() if self._cached_positions else None

    def emergency_stop(self) -> bool:
        """Immediately stop all motion."""
        self._set_status(HandStatus.EMERGENCY_STOP)
        resp = self._send_command("emergency_stop")
        return resp is not None and resp.get("ok", False)
