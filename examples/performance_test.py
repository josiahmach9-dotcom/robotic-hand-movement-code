#!/usr/bin/env python3
"""
Performance Test - Measure speed and accuracy of gesture execution.

Times gesture execution and reports throughput.
Useful for tuning serial baudrate and interpolation steps.

Run: python examples/performance_test.py
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from robotic_hand_controller import RoboticHandController, HandGestures
from robotic_hand_controller.drivers import GenericServoDriver
from robotic_hand_controller.config_loader import ConfigManager


def main():
    print("=== Robotic Hand - Performance Test ===\n")
    
    config = ConfigManager()
    driver = GenericServoDriver(port=config.serial_port, baudrate=config.baudrate)
    controller = RoboticHandController(driver, config=config)
    
    try:
        if not controller.initialize():
            print("Connection failed. Skipping hardware test.")
            print("Running gesture generation benchmark only.\n")
        else:
            # Time single gesture
            start = time.perf_counter()
            controller.execute_gesture("open_hand", hold_time=0.1)
            elapsed = time.perf_counter() - start
            print(f"Single gesture (open_hand): {elapsed:.3f}s")
            
            # Time sequence
            gestures = ["open_hand", "closed_fist", "thumbs_up"]
            start = time.perf_counter()
            controller.execute_sequence(gestures, hold_time=0.1, pause_between=0.05)
            elapsed = time.perf_counter() - start
            print(f"Sequence (3 gestures): {elapsed:.3f}s")
            print(f"Average per gesture: {elapsed/3:.3f}s\n")
        
        # Gesture generation benchmark (no hardware)
        print("Gesture generation (no hardware):")
        start = time.perf_counter()
        for _ in range(100):
            HandGestures.open_hand()
            HandGestures.closed_fist()
            HandGestures.wave(steps=10)
        elapsed = time.perf_counter() - start
        print(f"  100 iterations: {elapsed:.3f}s")
        print(f"  Per iteration: {elapsed/100*1000:.2f}ms")
        
    except KeyboardInterrupt:
        print("\nInterrupted")
    finally:
        controller.shutdown()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
