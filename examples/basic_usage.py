#!/usr/bin/env python3
"""
Basic Usage Example - Simple connection and gesture execution.
Run: python examples/basic_usage.py
"""

import sys
import logging

# Add parent to path for standalone execution
sys.path.insert(0, ".")

from robotic_hand_controller import RoboticHandController

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def main():
    print("=== Robotic Hand Controller - Basic Usage ===\n")

    # Create controller (uses config.json for hardware settings)
    controller = RoboticHandController()

    # Initialize connection
    print("Connecting to robotic hand...")
    if not controller.initialize():
        print("ERROR: Could not connect. Check config.json and serial port.")
        print("Tip: Run python examples/test_hardware.py to detect ports")
        return 1

    try:
        print("Connected! Executing gestures...\n")

        # Open hand
        print("1. Open hand")
        controller.execute_gesture("open_hand", hold_time=1.0)

        # Closed fist
        print("2. Closed fist")
        controller.execute_gesture("closed_fist", hold_time=1.0)

        # Thumbs up
        print("3. Thumbs up")
        controller.execute_gesture("thumbs_up", hold_time=1.0)

        # Peace sign
        print("4. Peace sign")
        controller.execute_gesture("peace_sign", hold_time=1.0)

        # Point
        print("5. Point")
        controller.execute_gesture("point", hold_time=1.0)

        # Back to open
        print("6. Open hand (final)")
        controller.execute_gesture("open_hand", hold_time=0.5)

        print("\nAll gestures completed successfully!")
        print("Status:", controller.get_status())

    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        controller.shutdown()
        print("Disconnected.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
