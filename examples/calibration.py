#!/usr/bin/env python3
"""
Joint Calibration - Interactive joint position calibration.
Run: python examples/calibration.py
"""

import sys
import json
import logging

sys.path.insert(0, ".")

from robotic_hand_controller import RoboticHandController
from robotic_hand_controller.drivers.base_driver import JointName

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main():
    print("=== Robotic Hand - Joint Calibration ===\n")
    print("This script helps calibrate joint offsets.")
    print("Adjust config.json calibration values based on your hardware.\n")

    with RoboticHandController() as controller:
        if not controller.get_status().get("connected"):
            print("ERROR: Not connected. Run test_hardware.py first.")
            return 1

        # Show current positions
        status = controller.get_status()
        if "positions" in status:
            print("Current joint positions:")
            for joint, pos in sorted(status["positions"].items()):
                print(f"  {joint}: {pos:.1f}°")
        else:
            print("Position feedback not available (generic servo mode).")

        # Test each finger with open/close
        print("\nTesting finger movements...")
        controller.execute_gesture("open_hand", hold_time=0.5)
        controller.execute_gesture("closed_fist", hold_time=0.5)
        controller.execute_gesture("open_hand", hold_time=0.5)

        print("\nCalibration complete. Edit config.json to add offsets if needed:")
        print("  calibration: {")
        for joint in JointName:
            print(f'    "{joint.value}_offset": 0,')
        print("  }")

    return 0


if __name__ == "__main__":
    sys.exit(main())
