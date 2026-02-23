"""Unit tests for gesture library."""

import pytest

from robotic_hand_controller.gestures import (
    HandGestures,
    ALL_JOINTS,
    _interpolate,
    _default_positions,
)


class TestHandGestures:
    """Tests for HandGestures class."""
    
    def test_open_hand(self):
        """Open hand has all joints at 0."""
        pos = HandGestures.open_hand()
        for joint in ALL_JOINTS:
            assert joint in pos
            assert pos[joint] == 0.0
    
    def test_closed_fist(self):
        """Closed fist has fingers flexed."""
        pos = HandGestures.closed_fist()
        assert pos["thumb_base"] == 45.0
        assert pos["index_base"] == 90.0
        assert pos["pinky_tip"] == 90.0
    
    def test_thumbs_up(self):
        """Thumbs up: thumb extended, others closed."""
        pos = HandGestures.thumbs_up()
        assert pos["thumb_base"] == -30.0
        assert pos["thumb_mid"] == 0.0
        assert pos["index_base"] == 90.0
    
    def test_thumbs_down(self):
        """Thumbs down mirrors thumbs up."""
        pos = HandGestures.thumbs_down()
        assert pos["thumb_base"] == 45.0
        assert pos["index_base"] == 90.0
    
    def test_peace_sign(self):
        """Peace: index and middle extended."""
        pos = HandGestures.peace_sign()
        assert pos["index_base"] == 0.0
        assert pos["middle_base"] == 0.0
        assert pos["ring_base"] == 90.0
    
    def test_ok_sign(self):
        """OK: thumb and index touching."""
        pos = HandGestures.ok_sign()
        assert pos["thumb_base"] == 20.0
        assert pos["index_base"] == 20.0
    
    def test_point(self):
        """Point: only index extended."""
        pos = HandGestures.point()
        assert pos["index_base"] == 0.0
        assert pos["middle_base"] == 90.0
    
    def test_rock_n_roll(self):
        """Rock: index and pinky extended."""
        pos = HandGestures.rock_n_roll()
        assert pos["index_base"] == 0.0
        assert pos["pinky_base"] == 0.0
        assert pos["middle_base"] == 90.0
    
    def test_wave_returns_sequence(self):
        """Wave returns list of position dicts."""
        sequence = HandGestures.wave(steps=5)
        assert isinstance(sequence, list)
        assert len(sequence) > 1
        for pos in sequence:
            assert "wrist_roll" in pos
            assert isinstance(pos["wrist_roll"], (int, float))
    
    def test_get_all_gestures(self):
        """get_all_gestures returns dict of gestures."""
        gestures = HandGestures.get_all_gestures()
        assert "open_hand" in gestures
        assert "thumbs_up" in gestures
        assert "wave" not in gestures  # wave is multi-step, not single pose


class TestInterpolation:
    """Tests for interpolation helper."""
    
    def test_interpolate_steps(self):
        """Interpolation produces correct number of steps."""
        start = _default_positions()
        end = start.copy()
        end["thumb_base"] = 90.0
        
        seq = _interpolate(start, end, steps=10)
        assert len(seq) == 11  # 0 to 10 inclusive
        assert seq[0]["thumb_base"] == 0.0
        assert seq[10]["thumb_base"] == 90.0
    
    def test_interpolate_single_step(self):
        """Single step returns only end position."""
        start = {"a": 0}
        end = {"a": 100}
        seq = _interpolate(start, end, steps=1)
        assert len(seq) == 1
        assert seq[0]["a"] == 100
