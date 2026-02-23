"""
Hardware Abstraction Layer (HAL) for robotic hand control.
Abstract base class that any hardware type can inherit from.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, Optional, List
import logging


class JointName(Enum):
    """Joint names for 17 joints: 5 fingers × 3 joints + 2 wrist joints."""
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
    WRIST_ROTATE = "wrist_rotate"
    WRIST_FLEX = "wrist_flex"


class RoboticHandDriver(ABC):
    """
    Abstract base class for robotic hand hardware drivers.
    All hardware-specific drivers must inherit from this class.
    """

    NUM_JOINTS = 17

    def __init__(self):
        self._connected = False
        self._logger = logging.getLogger(self.__class__.__name__)

    @property
    def is_connected(self) -> bool:
        """Check if driver is connected to hardware."""
        return self._connected

    @abstractmethod
    def connect(self, **kwargs) -> bool:
        """
        Establish connection to the robotic hand hardware.
        
        Returns:
            True if connection successful, False otherwise.
        """
        pass

    @abstractmethod
    def disconnect(self) -> bool:
        """
        Safely disconnect from the robotic hand hardware.
        
        Returns:
            True if disconnection successful, False otherwise.
        """
        pass

    @abstractmethod
    def set_joint_position(self, joint_name: JointName, position: float) -> bool:
        """
        Set position of a single joint.
        
        Args:
            joint_name: The joint to move
            position: Target position in degrees (0-90 typical)
            
        Returns:
            True if command sent successfully, False otherwise.
        """
        pass

    @abstractmethod
    def get_all_positions(self) -> Optional[Dict[JointName, float]]:
        """
        Get current positions of all joints.
        
        Returns:
            Dictionary mapping joint names to positions, or None if unavailable.
        """
        pass

    @abstractmethod
    def emergency_stop(self) -> bool:
        """
        Immediately stop all motion and release torque.
        
        Returns:
            True if emergency stop executed successfully.
        """
        pass

    def set_multiple_positions(self, positions: Dict[JointName, float]) -> bool:
        """
        Set positions for multiple joints.
        Default implementation sends commands sequentially.
        Override for hardware that supports batch commands.
        
        Args:
            positions: Dictionary of joint names to target positions
            
        Returns:
            True if all commands sent successfully.
        """
        success = True
        for joint_name, position in positions.items():
            if not self.set_joint_position(joint_name, position):
                success = False
                self._logger.warning(f"Failed to set position for {joint_name}")
        return success

    def get_status(self) -> Dict[str, any]:
        """
        Get driver status information.
        
        Returns:
            Dictionary with status details.
        """
        return {
            "connected": self._connected,
            "driver": self.__class__.__name__,
        }
