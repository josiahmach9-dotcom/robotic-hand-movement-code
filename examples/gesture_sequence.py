#!/usr/bin/env python3
"""
Gesture Sequence Example - Complex multi-gesture demo.

Demonstrates:
- Running a sequence of gestures with pauses
- Wave gesture (multi-step)
- Custom speed and hold time

Run: python examples/gesture_sequence.py
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from robotic_hand_controller import RoboticHandController
from robotic_hand_controller.drivers import GenericServoDriver
from robotic_hand_controller.config_loader import ConfigManager


def main():
    print("=== Robotic Hand - Gesture Sequence Demo ===\n")
    
    config = ConfigManager()
    driver = GenericServoDriver(port=config.serial_port, baudrate=config.baudrate)
    controller = RoboticHandController(driver, config=config)
    
    try:
        if not controller.initialize():
            print("Connection failed.")
            return 1
        
        # Sequence 1: Greeting
        print("Sequence 1: Greeting (wave + thumbs up)")
        controller.execute_wave(steps=8, hold_time=2.0)
        time.sleep(0.5)
        controller.execute_gesture("thumbs_up", hold_time=1.5)
        
        # Sequence 2: Counting
        print("\nSequence 2: Counting (1, 2, peace, rock)")
        sequence = ["point", "peace_sign", "rock_n_roll", "open_hand"]
        controller.execute_sequence(sequence, hold_time=1.0, pause_between=0.3)
        
        # Sequence 3: Expressions
        print("\nSequence 3: Expressions")
        controller.execute_sequence(
            ["ok_sign", "thumbs_up", "thumbs_down", "closed_fist", "open_hand"],
            speed=60,
            hold_time=0.8,
        )
        
        print("\nDemo complete!")
        
    except KeyboardInterrupt:
        print("\nInterrupted")
    finally:
        controller.shutdown()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
