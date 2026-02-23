# Installation Guide

## Prerequisites

- Python 3.8 or higher
- pip
- USB connection for robotic hand

## Step 1: Clone and Install

```bash
git clone <repository-url>
cd robotic-hand-controller
pip install -r requirements.txt
pip install -e .
```

## Step 2: Linux Serial Permissions

On Linux, add your user to the `dialout` group for serial access:

```bash
sudo usermod -a -G dialout $USER
# Log out and log back in for changes to take effect
```

Or use udev rules for persistent permissions:

```bash
# Create /etc/udev/rules.d/99-robotic-hand.rules
SUBSYSTEM=="tty", ATTRS{idVendor}=="*", MODE="0666"
```

Then reload udev:

```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

## Step 3: Configure

Edit `config.json`:

```json
{
  "hardware": {
    "type": "generic",
    "serial_port": "/dev/ttyUSB0",
    "baudrate": 115200
  }
}
```

- **Linux**: `/dev/ttyUSB0`, `/dev/ttyACM0`
- **macOS**: `/dev/cu.usbserial-*`, `/dev/tty.usbserial-*`
- **Windows**: `COM3`, `COM4`, etc.

## Step 4: Verify

```bash
python examples/test_hardware.py
```

This lists available ports and tests connection.

## Platform Notes

### Raspberry Pi

```bash
sudo apt update
sudo apt install python3-pip python3-venv
pip3 install -r requirements.txt
```

### Docker

See `Dockerfile` and `docker-compose.yml` for containerized deployment.
