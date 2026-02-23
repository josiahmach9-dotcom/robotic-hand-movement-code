#!/usr/bin/env python3
"""
Joint Calibration Example - Adjust joint position offsets.

Use this to compensate for mechanical variations or mounting differences.
Calibration values are stored in config.json.

Run: python examples/calibration.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from robotic_hand_controller.gestures import ALL_JOINTS


def main():
    print("=== Robotic Hand - Calibration ===\n")
    print("This script helps you set calibration offsets for each joint.")
    print("Offsets are added to gesture positions (in degrees).\n")
    
    config_path = Path(__file__).parent.parent / "config.json"
    with open(config_path) as f:
        config = json.load(f)
    
    calibration = config.get("calibration", {})
    
    print("Current calibration:")
    for joint in ALL_JOINTS:
        val = calibration.get(joint, 0)
        print(f"  {joint}: {val}°")
    
    print("\nTo modify calibration, edit config.json 'calibration' section.")
    print("Example: {\"thumb_base\": 5, \"index_base\": -3}")
    print("\nPositive offset = joint moves further in positive direction.")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
