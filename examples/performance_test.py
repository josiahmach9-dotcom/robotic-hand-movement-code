#!/usr/bin/env python3
"""
Performance test: speed and accuracy of gesture execution.
Run: python examples/performance_test.py
"""

import sys
import time

sys.path.insert(0, ".")

from robotic_hand_controller import RoboticHandController
from robotic_hand_controller.drivers import GenericServoDriver
from robotic_hand_controller.config_loader import ConfigManager


def main():
    print("=== Performance Test ===\n")

    config = ConfigManager()
    driver = GenericServoDriver(
        port=config.serial_port,
        baudrate=config.baudrate,
        speed_percent=100,
    )
    controller = RoboticHandController(driver=driver, config=config)

    try:
        if not controller.initialize():
            print("Connection failed.")
            sys.exit(1)

        # Test 1: Single gesture timing
        print("Test 1: Single gesture (open_hand) timing")
        start = time.perf_counter()
        controller.execute_gesture("open_hand", hold_time=0.1)
        elapsed = time.perf_counter() - start
        print(f"   Elapsed: {elapsed:.2f}s\n")

        # Test 2: Sequence timing
        print("Test 2: 5-gesture sequence timing")
        seq = ["open_hand", "closed_fist", "thumbs_up", "peace_sign", "point"]
        start = time.perf_counter()
        controller.execute_sequence(seq, hold_time=0.2, pause_between=0.1)
        elapsed = time.perf_counter() - start
        print(f"   Elapsed: {elapsed:.2f}s")
        print(f"   Per gesture: {elapsed/len(seq):.2f}s\n")

        # Test 3: Speed comparison
        print("Test 3: Speed comparison (open_hand at different speeds)")
        for speed in [25, 50, 75, 100]:
            controller.set_speed(speed / 100.0)
            start = time.perf_counter()
            controller.execute_gesture("open_hand", hold_time=0)
            elapsed = time.perf_counter() - start
            print(f"   Speed {speed}%: {elapsed:.2f}s")

        print("\nDone.")
    except KeyboardInterrupt:
        print("\nInterrupted.")
    finally:
        controller.shutdown()


if __name__ == "__main__":
    main()
