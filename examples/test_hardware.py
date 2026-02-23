#!/usr/bin/env python3
"""
Hardware Detection and Testing - Diagnose serial connection.

Lists all serial ports, tests connection, shows detailed errors.
Useful when: permission denied, port not found, connection fails.

Run: python examples/test_hardware.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))


def main():
    print("=== Robotic Hand - Hardware Diagnostic ===\n")
    
    # List ports
    try:
        from robotic_hand_controller.communication.serial_handler import SerialCommunication
        
        ports = SerialCommunication.list_ports()
        print(f"Available serial ports: {ports if ports else 'None found'}")
        
        detected = SerialCommunication.detect_port()
        print(f"Auto-detected port: {detected or 'None'}\n")
        
        if not ports:
            print("No serial ports found. Check:")
            print("  - USB cable connected")
            print("  - Driver installed (CH340, CP2102, etc.)")
            print("  - On Linux: ls /dev/ttyUSB* /dev/ttyACM*")
            return 1
        
        # Try connecting to first port
        print("Attempting connection to first port...")
        ser = SerialCommunication(port=ports[0], baudrate=115200)
        if ser.connect():
            print(f"  SUCCESS: Connected to {ports[0]}")
            ser.disconnect()
        else:
            print(f"  FAILED: Could not connect to {ports[0]}")
            print("\nCommon fixes:")
            print("  Linux: sudo usermod -a -G dialout $USER  (then logout/login)")
            print("  Linux: sudo chmod 666 /dev/ttyUSB0")
            print("  Windows: Install USB serial driver")
            return 1
            
    except ImportError as e:
        print(f"Import error: {e}")
        print("Install dependencies: pip install -r requirements.txt")
        return 1
    
    print("\nDiagnostic complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
