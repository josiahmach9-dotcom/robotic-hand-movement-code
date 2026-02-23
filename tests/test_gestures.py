"""Unit tests for gesture library."""

import pytest
from robotic_hand_controller.gestures import HandGestures, interpolate
from robotic_hand_controller.drivers.base_driver import JointName


class TestHandGestures:
    """Test gesture definitions."""

    def test_open_hand(self):
        """All joints should be 0 (extended)."""
        g = HandGestures.open_hand()
        assert len(g) == 17
        for pos in g.values():
            assert pos == 0

    def test_closed_fist(self):
        """All joints should be 90 (flexed)."""
        g = HandGestures.closed_fist()
        assert len(g) == 17
        for pos in g.values():
            assert pos == 90

    def test_thumbs_up(self):
        """Thumb extended, others closed."""
        g = HandGestures.thumbs_up()
        assert g[JointName.THUMB_BASE] == 45
        assert g[JointName.THUMB_MID] == 0
        assert g[JointName.THUMB_TIP] == 0
        assert g[JointName.INDEX_BASE] == 90

    def test_peace_sign(self):
        """Index and middle extended."""
        g = HandGestures.peace_sign()
        assert g[JointName.INDEX_BASE] == 0
        assert g[JointName.MIDDLE_BASE] == 0
        assert g[JointName.RING_BASE] == 90

    def test_point(self):
        """Only index extended."""
        g = HandGestures.point()
        assert g[JointName.INDEX_BASE] == 0
        assert g[JointName.MIDDLE_BASE] == 90

    def test_rock_n_roll(self):
        """Index and pinky extended."""
        g = HandGestures.rock_n_roll()
        assert g[JointName.INDEX_BASE] == 0
        assert g[JointName.PINKY_BASE] == 0
        assert g[JointName.MIDDLE_BASE] == 90

    def test_wave_returns_sequence(self):
        """Wave should return list of frames."""
        g = HandGestures.wave()
        assert isinstance(g, list)
        assert len(g) >= 3
        for frame in g:
            assert JointName.WRIST_ROTATE in frame

    def test_get_gesture_by_name(self):
        """Test get_gesture with valid names."""
        assert HandGestures.get_gesture("open_hand") is not None
        assert HandGestures.get_gesture("thumbs_up") is not None
        assert HandGestures.get_gesture("unknown") is None
        assert HandGestures.get_gesture("THUMBS_UP") is not None  # case insensitive


class TestInterpolation:
    """Test interpolation between gestures."""

    def test_interpolate_steps(self):
        """Verify correct number of steps."""
        start = HandGestures.open_hand()
        end = HandGestures.closed_fist()
        result = interpolate(start, end, steps=5)
        assert len(result) == 6  # 5 steps + 1 = 6 frames

    def test_interpolate_start_end(self):
        """First and last should match start/end."""
        start = HandGestures.open_hand()
        end = HandGestures.closed_fist()
        result = interpolate(start, end, steps=10)
        assert result[0][JointName.THUMB_BASE] == 0
        assert result[-1][JointName.THUMB_BASE] == 90
