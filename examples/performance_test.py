#!/usr/bin/env python3
"""
Performance Test - Speed and accuracy testing.
Run: python examples/performance_test.py
"""

import sys
import time
import logging

sys.path.insert(0, ".")

from robotic_hand_controller import RoboticHandController

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def main():
    print("=== Robotic Hand - Performance Test ===\n")

    with RoboticHandController() as controller:
        if not controller.get_status().get("connected"):
            print("ERROR: Not connected.")
            return 1

        # Speed test: open/close cycles
        num_cycles = 5
        print(f"Running {num_cycles} open/close cycles...")

        start = time.perf_counter()
        for i in range(num_cycles):
            controller.execute_gesture("open_hand", hold_time=0.1)
            controller.execute_gesture("closed_fist", hold_time=0.1)
        elapsed = time.perf_counter() - start

        print(f"  Completed in {elapsed:.2f}s")
        print(f"  Average: {elapsed/num_cycles:.2f}s per cycle")
        print(f"  Throughput: {num_cycles*2/elapsed:.1f} gestures/sec")

        # Single gesture timing
        print("\nSingle gesture timing:")
        start = time.perf_counter()
        controller.execute_gesture("thumbs_up", hold_time=0)
        single = time.perf_counter() - start
        print(f"  thumbs_up: {single*1000:.0f}ms")

    print("\nPerformance test complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
