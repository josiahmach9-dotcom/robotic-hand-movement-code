"""
Hardware Abstraction Layer (HAL) for robotic hand control.

Abstract base class defining the interface for all hardware drivers.
Supports 17 joints: 5 fingers × 3 joints + 2 wrist joints.
"""

from abc import ABC, abstractmethod
from enum import Enum
from typing import Dict, Optional
import logging


class JointName(Enum):
    """Joint identifiers for the robotic hand (17 joints total)."""
    THUMB_BASE = "thumb_base"
    THUMB_MID = "thumb_mid"
    THUMB_TIP = "thumb_tip"
    INDEX_BASE = "index_base"
    INDEX_MID = "index_mid"
    INDEX_TIP = "index_tip"
    MIDDLE_BASE = "middle_base"
    MIDDLE_MID = "middle_mid"
    MIDDLE_TIP = "middle_tip"
    RING_BASE = "ring_base"
    RING_MID = "ring_mid"
    RING_TIP = "ring_tip"
    PINKY_BASE = "pinky_base"
    PINKY_MID = "pinky_mid"
    PINKY_TIP = "pinky_tip"
    WRIST_ROLL = "wrist_roll"
    WRIST_PITCH = "wrist_pitch"


ALL_JOINT_NAMES = [j.value for j in JointName]


class DriverStatus(Enum):
    """Driver connection and operational status."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"
    EMERGENCY_STOP = "emergency_stop"


class RoboticHandDriver(ABC):
    """
    Abstract base class for robotic hand hardware drivers.
    
    All hardware-specific drivers (Unitree, Tesla, generic servo) must inherit
    from this class and implement the abstract methods.
    
    Joint layout:
    - Thumb: BASE, MID, TIP (special range -30 to 45° for opposition)
    - Index, Middle, Ring, Pinky: BASE, MID, TIP (0 to 90°)
    - Wrist: ROLL, PITCH
    """
    
    NUM_JOINTS = 17
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        self._status = DriverStatus.DISCONNECTED
        self._logger = logger or logging.getLogger(self.__class__.__name__)
    
    @property
    def status(self) -> DriverStatus:
        """Current driver status."""
        return self._status
    
    @property
    def is_connected(self) -> bool:
        """Check if driver is connected to hardware."""
        return self._status == DriverStatus.CONNECTED
    
    @abstractmethod
    def connect(self) -> bool:
        """
        Establish connection to the robotic hand hardware.
        
        Returns:
            True if connection successful, False otherwise
        """
        pass
    
    @abstractmethod
    def disconnect(self) -> None:
        """Close connection to hardware and release resources."""
        pass
    
    @abstractmethod
    def set_joint_position(self, joint_name: str, position: float) -> bool:
        """
        Set a single joint to a specific position.
        
        Args:
            joint_name: Joint identifier (e.g., 'thumb_base', 'index_mid')
            position: Target position in degrees
            
        Returns:
            True if command sent successfully
        """
        pass
    
    def set_positions(self, positions: Dict[str, float]) -> bool:
        """
        Set multiple joints to specified positions.
        
        Args:
            positions: Dictionary mapping joint names to positions
            
        Returns:
            True if all commands sent successfully
        """
        success = True
        for joint_name, position in positions.items():
            if not self.set_joint_position(joint_name, position):
                success = False
                self._logger.warning(f"Failed to set {joint_name} to {position}")
        return success
    
    @abstractmethod
    def get_all_positions(self) -> Optional[Dict[str, float]]:
        """
        Read current positions of all joints from hardware.
        
        Returns:
            Dictionary of joint positions, or None if read failed
        """
        pass
    
    @abstractmethod
    def emergency_stop(self) -> None:
        """
        Immediately halt all motion and release/relax joints.
        Should be callable at any time.
        """
        pass
    
    def check_status(self) -> bool:
        """
        Verify hardware is responsive and operational.
        
        Returns:
            True if hardware is healthy
        """
        if not self.is_connected:
            return False
        positions = self.get_all_positions()
        return positions is not None
    
    def __enter__(self) -> "RoboticHandDriver":
        """Context manager entry - connect to hardware."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit - disconnect from hardware."""
        self.disconnect()
