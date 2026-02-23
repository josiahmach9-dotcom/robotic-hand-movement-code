"""
Post-install setup utilities for robotic hand controller.

Run: python -m robotic_hand_controller.setup_scripts
"""

import platform
import subprocess
import sys


def fix_permissions():
    """Suggest permission fixes for /dev/ttyUSB* on Linux."""
    if platform.system() != "Linux":
        print("Permission fix is for Linux only.")
        return
    
    print("To fix serial port permissions on Linux:")
    print("  sudo usermod -a -G dialout $USER")
    print("  (Then log out and back in)")
    print("\nOr temporarily:")
    print("  sudo chmod 666 /dev/ttyUSB0")


def install_udev_rules():
    """Print udev rules for common USB-serial adapters."""
    rules = '''# Robotic Hand - USB Serial
# Save to /etc/udev/rules.d/99-robotic-hand.rules
# Then: sudo udevadm control --reload-rules

SUBSYSTEM=="tty", ATTRS{idVendor}=="1a86", MODE="0666"
SUBSYSTEM=="tty", ATTRS{idVendor}=="10c4", MODE="0666"
SUBSYSTEM=="tty", ATTRS{idVendor}=="2341", MODE="0666"
'''
    print(rules)


def test_ports():
    """Enumerate and test serial ports."""
    try:
        from robotic_hand_controller.communication.serial_handler import (
            SerialCommunication,
        )
        ports = SerialCommunication.list_ports()
        print(f"Available ports: {ports}")
        detected = SerialCommunication.detect_port()
        print(f"Auto-detect: {detected}")
    except ImportError:
        print("Install pyserial: pip install pyserial")


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m robotic_hand_controller.setup_scripts <command>")
        print("Commands: permissions, udev, ports")
        return
    
    cmd = sys.argv[1].lower()
    if cmd == "permissions":
        fix_permissions()
    elif cmd == "udev":
        install_udev_rules()
    elif cmd == "ports":
        test_ports()
    else:
        print(f"Unknown command: {cmd}")


if __name__ == "__main__":
    main()
