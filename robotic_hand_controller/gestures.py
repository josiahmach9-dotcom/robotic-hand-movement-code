"""
Hand gesture library for robotic hand control.
Static methods return joint position dictionaries for common gestures.
"""

import numpy as np
from typing import Dict, List, Optional
from robotic_hand_controller.drivers.base_driver import JointName


def _all_joints() -> List[JointName]:
    """Return all 17 joint names in order."""
    return [
        JointName.THUMB_BASE, JointName.THUMB_MID, JointName.THUMB_TIP,
        JointName.INDEX_BASE, JointName.INDEX_MID, JointName.INDEX_TIP,
        JointName.MIDDLE_BASE, JointName.MIDDLE_MID, JointName.MIDDLE_TIP,
        JointName.RING_BASE, JointName.RING_MID, JointName.RING_TIP,
        JointName.PINKY_BASE, JointName.PINKY_MID, JointName.PINKY_TIP,
        JointName.WRIST_PITCH, JointName.WRIST_ROLL,
    ]


def _base_positions() -> Dict[JointName, float]:
    """Base dict with all joints at 0."""
    return {j: 0.0 for j in _all_joints()}


class HandGestures:
    """
    Static gesture definitions for robotic hand.
    All positions in degrees (0-90 typical for fingers).
    """

    @staticmethod
    def open_hand() -> Dict[JointName, float]:
        """
        All fingers extended, hand open.
        Returns joint positions (0 = extended).
        """
        return _base_positions()

    @staticmethod
    def closed_fist() -> Dict[JointName, float]:
        """
        All fingers flexed into fist.
        Base/Mid/Tip joints at 90 degrees.
        """
        pos = _base_positions()
        for j in _all_joints():
            if j != JointName.WRIST_PITCH and j != JointName.WRIST_ROLL:
                pos[j] = 90.0
        return pos

    @staticmethod
    def thumbs_up() -> Dict[JointName, float]:
        """
        Thumb extended upward, other fingers closed.
        """
        pos = HandGestures.closed_fist()
        pos[JointName.THUMB_BASE] = 45.0
        pos[JointName.THUMB_MID] = 0.0
        pos[JointName.THUMB_TIP] = 0.0
        return pos

    @staticmethod
    def thumbs_down() -> Dict[JointName, float]:
        """
        Thumb extended downward (inverted thumbs up).
        """
        pos = HandGestures.closed_fist()
        pos[JointName.THUMB_BASE] = -30.0
        pos[JointName.THUMB_MID] = 0.0
        pos[JointName.THUMB_TIP] = 0.0
        return pos

    @staticmethod
    def peace_sign() -> Dict[JointName, float]:
        """
        Index and middle fingers extended, others closed.
        """
        pos = HandGestures.closed_fist()
        pos[JointName.INDEX_BASE] = 0.0
        pos[JointName.INDEX_MID] = 0.0
        pos[JointName.INDEX_TIP] = 0.0
        pos[JointName.MIDDLE_BASE] = 0.0
        pos[JointName.MIDDLE_MID] = 0.0
        pos[JointName.MIDDLE_TIP] = 0.0
        return pos

    @staticmethod
    def ok_sign() -> Dict[JointName, float]:
        """
        Thumb and index touching (O shape), others extended.
        """
        pos = HandGestures.open_hand()
        pos[JointName.THUMB_BASE] = 30.0
        pos[JointName.THUMB_MID] = 45.0
        pos[JointName.THUMB_TIP] = 45.0
        pos[JointName.INDEX_BASE] = 30.0
        pos[JointName.INDEX_MID] = 45.0
        pos[JointName.INDEX_TIP] = 45.0
        pos[JointName.MIDDLE_BASE] = 0.0
        pos[JointName.RING_BASE] = 0.0
        pos[JointName.PINKY_BASE] = 0.0
        return pos

    @staticmethod
    def point() -> Dict[JointName, float]:
        """
        Only index finger extended, others closed.
        """
        pos = HandGestures.closed_fist()
        pos[JointName.INDEX_BASE] = 0.0
        pos[JointName.INDEX_MID] = 0.0
        pos[JointName.INDEX_TIP] = 0.0
        return pos

    @staticmethod
    def rock_n_roll() -> Dict[JointName, float]:
        """
        Index and pinky extended (rock hand sign).
        """
        pos = HandGestures.closed_fist()
        pos[JointName.INDEX_BASE] = 0.0
        pos[JointName.INDEX_MID] = 0.0
        pos[JointName.INDEX_TIP] = 0.0
        pos[JointName.PINKY_BASE] = 0.0
        pos[JointName.PINKY_MID] = 0.0
        pos[JointName.PINKY_TIP] = 0.0
        return pos

    @staticmethod
    def wave() -> List[Dict[JointName, float]]:
        """
        Sequence of wrist rotation positions for waving motion.
        Returns list of position dicts for interpolation.
        """
        base = HandGestures.open_hand()
        return [
            {**base, JointName.WRIST_ROLL: -30.0},
            {**base, JointName.WRIST_ROLL: 30.0},
            {**base, JointName.WRIST_ROLL: -30.0},
        ]

    @staticmethod
    def interpolate(
        start: Dict[JointName, float],
        end: Dict[JointName, float],
        steps: int = 10,
    ) -> List[Dict[JointName, float]]:
        """
        Smooth interpolation between two position dicts.
        Returns list of intermediate position dicts.
        """
        if steps < 2:
            return [end]
        result = []
        for i in range(steps + 1):
            t = i / steps
            pos = {}
            for j in _all_joints():
                s = start.get(j, 0.0)
                e = end.get(j, 0.0)
                pos[j] = float(np.clip(s + (e - s) * t, 0, 90))
            result.append(pos)
        return result

    @staticmethod
    def list_gestures() -> List[str]:
        """Return names of all available single-pose gestures."""
        return [
            "open_hand",
            "closed_fist",
            "thumbs_up",
            "thumbs_down",
            "peace_sign",
            "ok_sign",
            "point",
            "rock_n_roll",
        ]

    @staticmethod
    def get_gesture(name: str) -> Optional[Dict[JointName, float]]:
        """Get gesture by name. Returns None for wave (use get_wave_sequence)."""
        if name == "wave":
            return None
        method = getattr(HandGestures, name, None)
        if callable(method) and not name.startswith("_"):
            try:
                return method()
            except Exception:
                pass
        return None
