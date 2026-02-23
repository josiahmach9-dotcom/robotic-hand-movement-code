#!/usr/bin/env python3
"""
Gesture Sequence Example - Complex multi-gesture demo.
Run: python examples/gesture_sequence.py
"""

import sys
import logging

sys.path.insert(0, ".")

from robotic_hand_controller import RoboticHandController

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main():
    print("=== Robotic Hand Controller - Gesture Sequence Demo ===\n")

    # Use context manager for automatic connect/disconnect
    with RoboticHandController() as controller:
        if not controller.get_status().get("connected"):
            print("ERROR: Not connected. Check serial port.")
            return 1

        # Demo sequence: greeting and expressions
        sequence = [
            "open_hand",      # Start open
            "wave",           # Wave hello (multi-frame)
            "thumbs_up",      # Approval
            "peace_sign",     # Victory
            "ok_sign",        # OK
            "rock_n_roll",    # Rock on
            "point",          # Point
            "closed_fist",    # Fist
            "open_hand",      # End open
        ]

        print("Running sequence:", " -> ".join(sequence))
        print()

        success = controller.execute_sequence(
            sequence,
            speed=0.7,
            hold_time=0.8,
            pause_between=0.4,
        )

        if success:
            print("\nSequence completed successfully!")
        else:
            print("\nSequence had errors.")

    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
