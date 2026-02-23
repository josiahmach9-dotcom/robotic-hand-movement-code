#!/usr/bin/env python3
"""
Basic Usage Example - Simple connection and gesture execution.

Demonstrates:
1. Creating a driver and controller
2. Connecting to the robotic hand
3. Executing individual gestures
4. Safely disconnecting

Run: python examples/basic_usage.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from robotic_hand_controller import RoboticHandController
from robotic_hand_controller.drivers import GenericServoDriver
from robotic_hand_controller.config_loader import ConfigManager


def main():
    print("=== Robotic Hand - Basic Usage ===\n")
    
    # Load config
    config = ConfigManager()
    print(f"Using port: {config.serial_port}")
    
    # Create driver and controller
    driver = GenericServoDriver(
        port=config.serial_port,
        baudrate=config.baudrate,
    )
    controller = RoboticHandController(driver, config=config)
    
    try:
        print("1. Connecting...")
        if not controller.initialize():
            print("   Failed to connect. Check hardware and port.")
            print("   On Linux, you may need: sudo usermod -a -G dialout $USER")
            return 1
        
        print("   Connected!\n")
        
        print("2. Executing gestures...")
        for gesture in ["open_hand", "closed_fist", "thumbs_up"]:
            print(f"   - {gesture}")
            controller.execute_gesture(gesture, hold_time=0.5)
        
        print("\n3. Status:", controller.get_status()["driver_status"])
        
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    finally:
        print("\n4. Disconnecting...")
        controller.shutdown()
        print("   Done.")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
