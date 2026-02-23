#!/usr/bin/env python3
"""
Hardware Detection and Testing - Lists serial ports and tests connection.
Run: python examples/test_hardware.py
"""

import sys

sys.path.insert(0, ".")

from robotic_hand_controller.communication.serial_handler import SerialCommunication


def main():
    print("=== Robotic Hand - Hardware Detection ===\n")

    # List all available serial ports
    ports = SerialCommunication.list_available_ports()

    if not ports:
        print("No serial ports found.")
        print("\nTroubleshooting:")
        print("  - Ensure hand is connected via USB")
        print("  - On Linux: sudo usermod -a -G dialout $USER (then logout/login)")
        print("  - On Linux: Check /dev/ttyUSB* or /dev/ttyACM*")
        print("  - On Windows: Check Device Manager for COM ports")
        print("  - On macOS: Check /dev/cu.usb* or /dev/tty.usb*")
        return 1

    print(f"Found {len(ports)} serial port(s):\n")
    for i, p in enumerate(ports, 1):
        print(f"  {i}. {p['port']}")
        print(f"     Description: {p['description']}")
        print(f"     Manufacturer: {p['manufacturer']}")
        print()

    # Auto-detect
    detected = SerialCommunication.detect_port()
    if detected:
        print(f"Auto-detected port: {detected}\n")
    else:
        print("Could not auto-detect port.\n")

    # Test connection to first port
    if ports:
        test_port = ports[0]["port"]
        print(f"Testing connection to {test_port}...")
        ser = SerialCommunication(port=test_port, baudrate=115200)
        if ser.connect():
            print("  Connection OK!")
            ser.disconnect()
        else:
            print("  Connection FAILED (port may be in use or permission denied)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
