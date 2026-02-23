# Installation Guide

## Prerequisites

- Python 3.8 or higher
- USB serial port (for hardware connection)
- pip

## Step 1: Clone and Enter Project

```bash
cd robotic-hand-control-system
```

## Step 2: Create Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
# or: venv\Scripts\activate  # Windows
```

## Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 4: Install Package

```bash
pip install -e .
```

This installs the package in editable mode so you can modify and run without reinstalling.

## Step 5: Linux Serial Permissions

On Linux, add your user to the `dialout` group for USB serial access:

```bash
sudo usermod -aG dialout $USER
```

Log out and back in for the change to take effect.

### Optional: udev Rules

Create `/etc/udev/rules.d/99-robotic-hand.rules`:

```
# USB serial devices
KERNEL=="ttyUSB[0-9]*", MODE="0666"
KERNEL=="ttyACM[0-9]*", MODE="0666"
```

Then:

```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

## Step 6: Verify Installation

```bash
python examples/test_hardware.py
```

## Docker Installation

```bash
docker build -t robotic-hand .
docker run -it --device=/dev/ttyUSB0 robotic-hand python examples/basic_usage.py
```

## Raspberry Pi

1. Enable serial: `sudo raspi-config` → Interface Options → Serial
2. Disable serial console if needed
3. Follow steps 1-6 above
