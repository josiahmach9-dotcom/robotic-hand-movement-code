#!/usr/bin/env python3
"""
Gesture sequence demo: complex multi-gesture demonstration.
Run: python examples/gesture_sequence.py
"""

import sys
import time

sys.path.insert(0, ".")

from robotic_hand_controller import RoboticHandController
from robotic_hand_controller.drivers import GenericServoDriver
from robotic_hand_controller.config_loader import ConfigManager


def main():
    print("=== Gesture Sequence Demo ===\n")

    config = ConfigManager()
    driver = GenericServoDriver(
        port=config.serial_port,
        baudrate=config.baudrate,
        speed_percent=60,
    )
    controller = RoboticHandController(driver=driver, config=config)

    # Complex sequence: open -> fist -> thumbs up -> peace -> point -> rock -> wave
    sequence = [
        "open_hand",
        "closed_fist",
        "thumbs_up",
        "thumbs_down",
        "peace_sign",
        "ok_sign",
        "point",
        "rock_n_roll",
        "wave",
    ]

    try:
        print("Connecting...")
        if not controller.initialize():
            print("Connection failed.")
            sys.exit(1)

        print(f"Running sequence of {len(sequence)} gestures:\n")
        for i, name in enumerate(sequence, 1):
            print(f"  {i}. {name}")
        print()

        controller.execute_sequence(
            sequence,
            hold_time=1.0,
            pause_between=0.5,
        )

        print("\nSequence complete!")
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        controller.shutdown()


if __name__ == "__main__":
    main()
