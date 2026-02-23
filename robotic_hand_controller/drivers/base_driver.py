"""
Hardware Abstraction Layer (HAL) for robotic hand control.
Abstract base class that all hardware drivers inherit from.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, Optional, Any
import logging


class JointName(Enum):
    """Joint names for 17-DOF hand (5 fingers × 3 joints + 2 wrist joints)."""
    # Thumb
    THUMB_BASE = "thumb_base"
    THUMB_MID = "thumb_mid"
    THUMB_TIP = "thumb_tip"
    # Index
    INDEX_BASE = "index_base"
    INDEX_MID = "index_mid"
    INDEX_TIP = "index_tip"
    # Middle
    MIDDLE_BASE = "middle_base"
    MIDDLE_MID = "middle_mid"
    MIDDLE_TIP = "middle_tip"
    # Ring
    RING_BASE = "ring_base"
    RING_MID = "ring_mid"
    RING_TIP = "ring_tip"
    # Pinky
    PINKY_BASE = "pinky_base"
    PINKY_MID = "pinky_mid"
    PINKY_TIP = "pinky_tip"
    # Wrist
    WRIST_PITCH = "wrist_pitch"
    WRIST_ROLL = "wrist_roll"


class HandStatus(Enum):
    """Status of the robotic hand connection and operation."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    BUSY = "busy"
    ERROR = "error"
    EMERGENCY_STOP = "emergency_stop"


class RoboticHandDriver(ABC):
    """
    Abstract base class for robotic hand hardware drivers.
    All hardware-specific drivers (Unitree, Tesla, Generic) must inherit from this.
    """

    NUM_JOINTS = 17

    def __init__(self, logger: Optional[logging.Logger] = None):
        self._logger = logger or logging.getLogger(self.__class__.__name__)
        self._status = HandStatus.DISCONNECTED
        self._last_error: Optional[str] = None

    @property
    def status(self) -> HandStatus:
        """Current connection/operation status."""
        return self._status

    @property
    def last_error(self) -> Optional[str]:
        """Last error message if status is ERROR."""
        return self._last_error

    @property
    def is_connected(self) -> bool:
        """Check if hand is connected and ready."""
        return self._status == HandStatus.CONNECTED

    def _set_status(self, status: HandStatus, error: Optional[str] = None) -> None:
        """Update status and optionally set error message."""
        self._status = status
        self._last_error = error
        if error:
            self._logger.error(error)

    @abstractmethod
    def connect(self, **kwargs) -> bool:
        """
        Establish connection to the robotic hand hardware.
        Returns True on success, False on failure.
        """
        pass

    @abstractmethod
    def disconnect(self) -> bool:
        """
        Safely disconnect from the robotic hand.
        Returns True on success.
        """
        pass

    @abstractmethod
    def set_joint_position(self, joint: JointName, position: float) -> bool:
        """
        Set a single joint to the specified position (degrees).
        Returns True on success.
        """
        pass

    def set_positions(self, positions: Dict[JointName, float]) -> bool:
        """
        Set multiple joints to specified positions.
        Default implementation sets each joint individually.
        Override for batch optimization.
        """
        success = True
        for joint, position in positions.items():
            if not self.set_joint_position(joint, position):
                success = False
        return success

    @abstractmethod
    def get_all_positions(self) -> Optional[Dict[JointName, float]]:
        """
        Get current positions of all joints.
        Returns dict of joint -> position (degrees), or None on error.
        """
        pass

    @abstractmethod
    def emergency_stop(self) -> bool:
        """
        Immediately stop all motion and release/secure joints.
        Returns True on success.
        """
        pass

    def check_status(self) -> HandStatus:
        """
        Verify hardware is responsive.
        Override for hardware-specific health checks.
        """
        return self._status

    def __enter__(self) -> "RoboticHandDriver":
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.disconnect()
