"""
Hand Gesture Library - Predefined gestures for robotic hand control.

Each gesture returns a dictionary mapping joint names to positions (0-90 degrees).
Supports smooth interpolation for multi-step gestures.
"""

from enum import Enum
from typing import Dict, List, Optional
import numpy as np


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


# All joint names as strings for dictionary keys
ALL_JOINTS = [j.value for j in JointName]


def _default_positions() -> Dict[str, float]:
    """Return default position dictionary with all joints at 0."""
    return {joint: 0.0 for joint in ALL_JOINTS}


def _interpolate(
    start: Dict[str, float],
    end: Dict[str, float],
    steps: int = 10
) -> List[Dict[str, float]]:
    """
    Smooth interpolation between two joint position dictionaries.
    
    Args:
        start: Starting positions
        end: Ending positions
        steps: Number of interpolation steps
        
    Returns:
        List of position dictionaries for smooth motion
    """
    if steps <= 1:
        return [end]
    
    sequence = []
    for i in range(steps + 1):
        t = i / steps
        positions = {}
        for joint in ALL_JOINTS:
            s = start.get(joint, 0)
            e = end.get(joint, 0)
            positions[joint] = s + (e - s) * t
        sequence.append(positions)
    return sequence


class HandGestures:
    """
    Static gesture definitions for robotic hand control.
    
    All positions are in degrees (0-90 typical range).
    Thumb has special range: -30 to 45 degrees for opposition.
    """
    
    @staticmethod
    def open_hand() -> Dict[str, float]:
        """
        All fingers extended, hand fully open.
        
        Returns:
            Joint positions for open hand pose
        """
        return {
            **{j: 0.0 for j in ALL_JOINTS},
            "wrist_roll": 0.0,
            "wrist_pitch": 0.0,
        }
    
    @staticmethod
    def closed_fist() -> Dict[str, float]:
        """
        All fingers flexed into a fist.
        
        Returns:
            Joint positions for closed fist
        """
        return {
            "thumb_base": 45.0,
            "thumb_mid": 45.0,
            "thumb_tip": 45.0,
            "index_base": 90.0,
            "index_mid": 90.0,
            "index_tip": 90.0,
            "middle_base": 90.0,
            "middle_mid": 90.0,
            "middle_tip": 90.0,
            "ring_base": 90.0,
            "ring_mid": 90.0,
            "ring_tip": 90.0,
            "pinky_base": 90.0,
            "pinky_mid": 90.0,
            "pinky_tip": 90.0,
            "wrist_roll": 0.0,
            "wrist_pitch": 0.0,
        }
    
    @staticmethod
    def thumbs_up() -> Dict[str, float]:
        """
        Thumb extended upward, other fingers closed.
        
        Returns:
            Joint positions for thumbs up gesture
        """
        return {
            "thumb_base": -30.0,
            "thumb_mid": 0.0,
            "thumb_tip": 0.0,
            "index_base": 90.0,
            "index_mid": 90.0,
            "index_tip": 90.0,
            "middle_base": 90.0,
            "middle_mid": 90.0,
            "middle_tip": 90.0,
            "ring_base": 90.0,
            "ring_mid": 90.0,
            "ring_tip": 90.0,
            "pinky_base": 90.0,
            "pinky_mid": 90.0,
            "pinky_tip": 90.0,
            "wrist_roll": 0.0,
            "wrist_pitch": 0.0,
        }
    
    @staticmethod
    def thumbs_down() -> Dict[str, float]:
        """
        Thumb extended downward (inverted thumbs up).
        
        Returns:
            Joint positions for thumbs down gesture
        """
        return {
            "thumb_base": 45.0,
            "thumb_mid": 45.0,
            "thumb_tip": 45.0,
            "index_base": 90.0,
            "index_mid": 90.0,
            "index_tip": 90.0,
            "middle_base": 90.0,
            "middle_mid": 90.0,
            "middle_tip": 90.0,
            "ring_base": 90.0,
            "ring_mid": 90.0,
            "ring_tip": 90.0,
            "pinky_base": 90.0,
            "pinky_mid": 90.0,
            "pinky_tip": 90.0,
            "wrist_roll": 0.0,
            "wrist_pitch": 0.0,
        }
    
    @staticmethod
    def peace_sign() -> Dict[str, float]:
        """
        Index and middle fingers extended, others closed.
        
        Returns:
            Joint positions for peace sign
        """
        return {
            "thumb_base": 45.0,
            "thumb_mid": 45.0,
            "thumb_tip": 45.0,
            "index_base": 0.0,
            "index_mid": 0.0,
            "index_tip": 0.0,
            "middle_base": 0.0,
            "middle_mid": 0.0,
            "middle_tip": 0.0,
            "ring_base": 90.0,
            "ring_mid": 90.0,
            "ring_tip": 90.0,
            "pinky_base": 90.0,
            "pinky_mid": 90.0,
            "pinky_tip": 90.0,
            "wrist_roll": 0.0,
            "wrist_pitch": 0.0,
        }
    
    @staticmethod
    def ok_sign() -> Dict[str, float]:
        """
        Thumb and index finger touching in a circle, others extended.
        
        Returns:
            Joint positions for OK sign
        """
        return {
            "thumb_base": 20.0,
            "thumb_mid": 45.0,
            "thumb_tip": 45.0,
            "index_base": 20.0,
            "index_mid": 45.0,
            "index_tip": 45.0,
            "middle_base": 0.0,
            "middle_mid": 0.0,
            "middle_tip": 0.0,
            "ring_base": 0.0,
            "ring_mid": 0.0,
            "ring_tip": 0.0,
            "pinky_base": 0.0,
            "pinky_mid": 0.0,
            "pinky_tip": 0.0,
            "wrist_roll": 0.0,
            "wrist_pitch": 0.0,
        }
    
    @staticmethod
    def point() -> Dict[str, float]:
        """
        Only index finger extended, pointing forward.
        
        Returns:
            Joint positions for pointing gesture
        """
        return {
            "thumb_base": 45.0,
            "thumb_mid": 45.0,
            "thumb_tip": 45.0,
            "index_base": 0.0,
            "index_mid": 0.0,
            "index_tip": 0.0,
            "middle_base": 90.0,
            "middle_mid": 90.0,
            "middle_tip": 90.0,
            "ring_base": 90.0,
            "ring_mid": 90.0,
            "ring_tip": 90.0,
            "pinky_base": 90.0,
            "pinky_mid": 90.0,
            "pinky_tip": 90.0,
            "wrist_roll": 0.0,
            "wrist_pitch": 0.0,
        }
    
    @staticmethod
    def rock_n_roll() -> Dict[str, float]:
        """
        Index and pinky fingers extended (rock hand sign).
        
        Returns:
            Joint positions for rock and roll gesture
        """
        return {
            "thumb_base": 45.0,
            "thumb_mid": 45.0,
            "thumb_tip": 45.0,
            "index_base": 0.0,
            "index_mid": 0.0,
            "index_tip": 0.0,
            "middle_base": 90.0,
            "middle_mid": 90.0,
            "middle_tip": 90.0,
            "ring_base": 90.0,
            "ring_mid": 90.0,
            "ring_tip": 90.0,
            "pinky_base": 0.0,
            "pinky_mid": 0.0,
            "pinky_tip": 0.0,
            "wrist_roll": 0.0,
            "wrist_pitch": 0.0,
        }
    
    @staticmethod
    def wave(steps: int = 10) -> List[Dict[str, float]]:
        """
        Sequence of wrist rotation positions for waving motion.
        
        Args:
            steps: Number of interpolation steps for smooth wave
            
        Returns:
            List of position dictionaries for wave sequence
        """
        base = _default_positions()
        base["wrist_roll"] = 0.0
        base["wrist_pitch"] = 0.0
        
        left = base.copy()
        left["wrist_roll"] = -30.0
        
        right = base.copy()
        right["wrist_roll"] = 30.0
        
        # Wave: center -> left -> right -> left -> center
        sequence = []
        sequence.extend(_interpolate(base, left, steps // 4))
        sequence.extend(_interpolate(left, right, steps // 2))
        sequence.extend(_interpolate(right, left, steps // 2))
        sequence.extend(_interpolate(left, base, steps // 4))
        
        return sequence
    
    @staticmethod
    def get_all_gestures() -> Dict[str, Dict[str, float]]:
        """
        Get dictionary of all single-pose gestures.
        
        Returns:
            Map of gesture name to position dictionary
        """
        return {
            "open_hand": HandGestures.open_hand(),
            "closed_fist": HandGestures.closed_fist(),
            "thumbs_up": HandGestures.thumbs_up(),
            "thumbs_down": HandGestures.thumbs_down(),
            "peace_sign": HandGestures.peace_sign(),
            "ok_sign": HandGestures.ok_sign(),
            "point": HandGestures.point(),
            "rock_n_roll": HandGestures.rock_n_roll(),
        }
