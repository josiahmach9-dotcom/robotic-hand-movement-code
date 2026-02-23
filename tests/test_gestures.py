"""
Unit tests for gesture library.
"""

import pytest
from robotic_hand_controller.drivers.base_driver import JointName
from robotic_hand_controller.gestures import HandGestures


class TestHandGestures:
    def test_open_hand_all_zero(self):
        pos = HandGestures.open_hand()
        for j, v in pos.items():
            assert v == 0.0

    def test_closed_fist_fingers_flexed(self):
        pos = HandGestures.closed_fist()
        for j in [JointName.INDEX_BASE, JointName.INDEX_MID, JointName.INDEX_TIP]:
            assert pos[j] == 90.0

    def test_thumbs_up_thumb_extended(self):
        pos = HandGestures.thumbs_up()
        assert pos[JointName.THUMB_BASE] == 45.0
        assert pos[JointName.THUMB_MID] == 0.0
        assert pos[JointName.THUMB_TIP] == 0.0

    def test_thumbs_down(self):
        pos = HandGestures.thumbs_down()
        assert pos[JointName.THUMB_BASE] == -30.0

    def test_peace_sign(self):
        pos = HandGestures.peace_sign()
        assert pos[JointName.INDEX_BASE] == 0.0
        assert pos[JointName.MIDDLE_BASE] == 0.0
        assert pos[JointName.RING_BASE] == 90.0  # closed

    def test_point(self):
        pos = HandGestures.point()
        assert pos[JointName.INDEX_BASE] == 0.0
        assert pos[JointName.MIDDLE_BASE] == 90.0

    def test_rock_n_roll(self):
        pos = HandGestures.rock_n_roll()
        assert pos[JointName.INDEX_BASE] == 0.0
        assert pos[JointName.PINKY_BASE] == 0.0

    def test_wave_returns_sequence(self):
        seq = HandGestures.wave()
        assert len(seq) == 3
        assert JointName.WRIST_ROLL in seq[0]
        assert seq[0][JointName.WRIST_ROLL] == -30.0
        assert seq[1][JointName.WRIST_ROLL] == 30.0

    def test_interpolate(self):
        start = HandGestures.open_hand()
        end = HandGestures.closed_fist()
        steps = 5
        result = HandGestures.interpolate(start, end, steps=steps)
        assert len(result) == steps + 1
        assert result[0][JointName.INDEX_BASE] == 0.0
        assert result[-1][JointName.INDEX_BASE] == 90.0

    def test_list_gestures(self):
        names = HandGestures.list_gestures()
        assert "open_hand" in names
        assert "thumbs_up" in names
        assert "wave" not in names  # wave is multi-step

    def test_get_gesture_by_name(self):
        pos = HandGestures.get_gesture("open_hand")
        assert pos is not None
        assert pos[JointName.THUMB_BASE] == 0.0

        pos = HandGestures.get_gesture("wave")
        assert pos is None  # wave returns sequence, not single pose

        pos = HandGestures.get_gesture("nonexistent")
        assert pos is None
