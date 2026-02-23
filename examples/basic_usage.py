#!/usr/bin/env python3
"""
Basic usage example: connect to robotic hand and execute simple gestures.
Run: python examples/basic_usage.py
"""

import sys
import time

# Add parent to path for standalone run
sys.path.insert(0, ".")

from robotic_hand_controller import RoboticHandController
from robotic_hand_controller.drivers import GenericServoDriver
from robotic_hand_controller.config_loader import ConfigManager
from robotic_hand_controller.gestures import HandGestures


def main():
    print("=== Robotic Hand Basic Usage ===\n")

    config = ConfigManager()
    driver = GenericServoDriver(
        port=config.serial_port,
        baudrate=config.baudrate,
        speed_percent=config.default_speed,
    )
    controller = RoboticHandController(driver=driver, config=config)

    try:
        print("1. Connecting to hand...")
        if not controller.initialize():
            print("   Failed to connect. Try:")
            print("   - Check USB cable and port")
            print("   - Run: python examples/test_hardware.py to list ports")
            sys.exit(1)
        print("   Connected!\n")

        print("2. Executing open_hand...")
        controller.execute_gesture("open_hand")
        time.sleep(1.5)

        print("3. Executing closed_fist...")
        controller.execute_gesture("closed_fist")
        time.sleep(1.5)

        print("4. Executing thumbs_up...")
        controller.execute_gesture("thumbs_up")
        time.sleep(1.5)

        print("5. Executing peace_sign...")
        controller.execute_gesture("peace_sign")
        time.sleep(1.5)

        print("\nDone! All gestures executed successfully.")
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    finally:
        controller.shutdown()
        print("Disconnected.")


if __name__ == "__main__":
    main()
