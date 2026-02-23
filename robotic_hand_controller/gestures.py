"""
Hand Gesture Library - Predefined gestures for robotic hand control.
Each gesture returns joint positions (0-90 degrees) with optional smooth interpolation.
"""

from typing import Dict, List, Union

from .drivers.base_driver import JointName

# Position constants (degrees): 0 = extended/open, 90 = flexed/closed
OPEN = 0
CLOSED = 90
HALF = 45


def _all_fingers_open() -> Dict[JointName, float]:
    """Base: all fingers extended."""
    return {j: OPEN for j in JointName}


def _all_fingers_closed() -> Dict[JointName, float]:
    """Base: all fingers flexed (fist)."""
    return {j: CLOSED for j in JointName}


def interpolate(
    start: Dict[JointName, float],
    end: Dict[JointName, float],
    steps: int = 10,
) -> List[Dict[JointName, float]]:
    """
    Smooth interpolation between two joint configurations.
    
    Args:
        start: Starting positions
        end: Ending positions
        steps: Number of intermediate steps
        
    Returns:
        List of position dictionaries for each step
    """
    result = []
    for i in range(steps + 1):
        t = i / steps
        positions = {}
        for joint in JointName:
            s = start.get(joint, OPEN)
            e = end.get(joint, OPEN)
            positions[joint] = s + (e - s) * t
        result.append(positions)
    return result


class HandGestures:
    """
    Static gesture definitions for robotic hand.
    All positions in degrees (0-90).
    """

    @staticmethod
    def open_hand() -> Dict[JointName, float]:
        """
        All fingers extended, hand fully open.
        Returns single frame (no sequence).
        """
        return _all_fingers_open()

    @staticmethod
    def closed_fist() -> Dict[JointName, float]:
        """
        All fingers flexed into fist.
        Returns single frame.
        """
        return _all_fingers_closed()

    @staticmethod
    def thumbs_up() -> Dict[JointName, float]:
        """
        Thumb extended upward, other fingers closed.
        Classic approval gesture.
        """
        pos = _all_fingers_closed()
        pos[JointName.THUMB_BASE] = 45
        pos[JointName.THUMB_MID] = 0
        pos[JointName.THUMB_TIP] = 0
        return pos

    @staticmethod
    def thumbs_down() -> Dict[JointName, float]:
        """
        Thumb pointed down, other fingers closed.
        Mirrors thumbs_up.
        """
        pos = _all_fingers_closed()
        pos[JointName.THUMB_BASE] = -30  # May need calibration for your hardware
        pos[JointName.THUMB_MID] = 90
        pos[JointName.THUMB_TIP] = 90
        return pos

    @staticmethod
    def peace_sign() -> Dict[JointName, float]:
        """
        Index and middle fingers extended, others closed.
        Victory/peace gesture.
        """
        pos = _all_fingers_closed()
        pos[JointName.INDEX_BASE] = OPEN
        pos[JointName.INDEX_MID] = OPEN
        pos[JointName.INDEX_TIP] = OPEN
        pos[JointName.MIDDLE_BASE] = OPEN
        pos[JointName.MIDDLE_MID] = OPEN
        pos[JointName.MIDDLE_TIP] = OPEN
        return pos

    @staticmethod
    def ok_sign() -> Dict[JointName, float]:
        """
        Thumb and index touching (forming circle), others extended.
        OK/approval gesture.
        """
        pos = _all_fingers_open()
        pos[JointName.THUMB_BASE] = 30
        pos[JointName.THUMB_MID] = 45
        pos[JointName.THUMB_TIP] = 45
        pos[JointName.INDEX_BASE] = 30
        pos[JointName.INDEX_MID] = 45
        pos[JointName.INDEX_TIP] = 45
        return pos

    @staticmethod
    def point() -> Dict[JointName, float]:
        """
        Only index finger extended, others closed.
        Pointing gesture.
        """
        pos = _all_fingers_closed()
        pos[JointName.INDEX_BASE] = OPEN
        pos[JointName.INDEX_MID] = OPEN
        pos[JointName.INDEX_TIP] = OPEN
        return pos

    @staticmethod
    def rock_n_roll() -> Dict[JointName, float]:
        """
        Index and pinky extended, middle and ring closed.
        Rock and roll / heavy metal gesture.
        """
        pos = _all_fingers_closed()
        pos[JointName.INDEX_BASE] = OPEN
        pos[JointName.INDEX_MID] = OPEN
        pos[JointName.INDEX_TIP] = OPEN
        pos[JointName.PINKY_BASE] = OPEN
        pos[JointName.PINKY_MID] = OPEN
        pos[JointName.PINKY_TIP] = OPEN
        return pos

    @staticmethod
    def wave() -> List[Dict[JointName, float]]:
        """
        Sequence of wrist rotation positions for waving motion.
        Returns list of frames for smooth interpolation.
        """
        base = _all_fingers_open()
        frames = []
        # Wrist rotate: -30 -> 30 -> -30
        for angle in [-30, 0, 30, 0, -30]:
            frame = dict(base)
            frame[JointName.WRIST_ROTATE] = angle
            frames.append(frame)
        return frames

    @staticmethod
    def pinch() -> Dict[JointName, float]:
        """
        Thumb and index tip touching, others relaxed.
        Precision grip.
        """
        pos = _all_fingers_open()
        pos[JointName.THUMB_BASE] = 30
        pos[JointName.THUMB_MID] = 60
        pos[JointName.THUMB_TIP] = 60
        pos[JointName.INDEX_BASE] = 30
        pos[JointName.INDEX_MID] = 60
        pos[JointName.INDEX_TIP] = 60
        return pos

    @staticmethod
    def get_gesture(name: str) -> Union[Dict[JointName, float], List[Dict[JointName, float]], None]:
        """
        Get gesture by name.
        
        Returns:
            Single frame dict, list of frames for sequences, or None if unknown
        """
        gestures = {
            "open_hand": HandGestures.open_hand,
            "closed_fist": HandGestures.closed_fist,
            "thumbs_up": HandGestures.thumbs_up,
            "thumbs_down": HandGestures.thumbs_down,
            "peace_sign": HandGestures.peace_sign,
            "ok_sign": HandGestures.ok_sign,
            "point": HandGestures.point,
            "rock_n_roll": HandGestures.rock_n_roll,
            "wave": HandGestures.wave,
            "pinch": HandGestures.pinch,
        }
        name = name.lower().replace(" ", "_")
        fn = gestures.get(name)
        if fn:
            return fn()
        return None
