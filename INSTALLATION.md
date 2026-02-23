# Installation Guide

## Requirements

- Python 3.8+
- USB serial port (for hardware connection)
- pyserial, numpy (see requirements.txt)

## Step 1: Clone and Install

```bash
git clone <repository-url>
cd robotic-hand-controller
pip install -r requirements.txt
pip install -e .
```

## Step 2: Serial Port Permissions (Linux)

```bash
# Add user to dialout group
sudo usermod -a -G dialout $USER
# Log out and back in for changes to take effect

# Or temporary fix:
sudo chmod 666 /dev/ttyUSB0
```

## Step 3: Udev Rules (Linux - Optional)

Create `/etc/udev/rules.d/99-robotic-hand.rules`:

```
SUBSYSTEM=="tty", ATTRS{idVendor}=="1a86", MODE="0666"
SUBSYSTEM=="tty", ATTRS{idVendor}=="10c4", MODE="0666"
```

Then: `sudo udevadm control --reload-rules`

## Step 4: Verify Installation

```bash
python examples/test_hardware.py
python -m pytest tests/ -v
```

## Platform Notes

### Windows
- Install CH340/CP2102 USB driver if needed
- Port typically `COM3`, `COM4`, etc.
- Update `config.json` with correct COM port

### macOS
- Port typically `/dev/cu.usbserial-*` or `/dev/cu.usbmodem*`
- No special permissions usually needed

### Raspberry Pi
- Same as Linux
- Ensure `pip` and `python3` are used
- Consider using `python3 -m venv venv` for isolation
