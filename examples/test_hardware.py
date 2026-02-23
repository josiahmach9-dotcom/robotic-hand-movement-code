#!/usr/bin/env python3
"""
Hardware detection and testing script.
Lists serial ports and tests connection.
Run: python examples/test_hardware.py
"""

import sys

sys.path.insert(0, ".")

from robotic_hand_controller.communication.serial_handler import SerialCommunication


def main():
    print("=== Robotic Hand Hardware Test ===\n")

    print("1. Enumerating serial ports...")
    ports = SerialCommunication.list_ports()
    if not ports:
        print("   No serial ports found.")
        print("   - Connect your robotic hand via USB")
        print("   - On Linux: add user to dialout group: sudo usermod -aG dialout $USER")
        sys.exit(1)

    for i, p in enumerate(ports, 1):
        print(f"   {i}. {p['device']}: {p['description']}")

    print("\n2. Auto-detecting port...")
    auto = SerialCommunication.auto_detect_port()
    if auto:
        print(f"   Suggested port: {auto}")
    else:
        print("   Could not auto-detect. Use first port or set in config.json")

    print("\n3. Testing connection...")
    comm = SerialCommunication(port=auto or ports[0]["device"], baudrate=115200)
    if comm.connect():
        print("   Connection successful!")
        comm.disconnect()
    else:
        print("   Connection failed. Check:")
        print("   - Port permissions (Linux: /dev/ttyUSB*)")
        print("   - Correct baudrate in config.json")
        print("   - Device is powered on")

    print("\nDone.")


if __name__ == "__main__":
    main()
