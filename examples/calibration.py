#!/usr/bin/env python3
"""
Joint position calibration script.
Use to find and save calibration offsets for your specific hardware.
Run: python examples/calibration.py
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, ".")

from robotic_hand_controller.drivers.base_driver import JointName
from robotic_hand_controller.gestures import HandGestures


def main():
    print("=== Joint Calibration ===\n")
    print("This script helps you calibrate joint positions for your robotic hand.")
    print("Edit config.json 'joint_calibration' section with offset values.")
    print("Positive offset = joint moves further in positive direction.\n")

    print("Reference positions for each gesture (degrees):\n")
    for name in HandGestures.list_gestures():
        g = HandGestures.get_gesture(name)
        if g:
            print(f"  {name}:")
            for j in sorted(g.keys(), key=lambda x: x.value):
                print(f"    {j.value}: {g[j]:.1f}")
            print()

    config_path = Path(__file__).parent.parent / "config.json"
    if config_path.exists():
        with open(config_path) as f:
            cfg = json.load(f)
        cal = cfg.get("joint_calibration", {})
        print("Current calibration offsets in config.json:")
        for k, v in cal.items():
            print(f"  {k}: {v}")
    else:
        print("config.json not found.")

    print("\nTo calibrate:")
    print("1. Run a gesture and observe actual positions")
    print("2. Add offsets to joint_calibration in config.json")
    print("3. Restart the controller to apply")


if __name__ == "__main__":
    main()
