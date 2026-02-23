# Robotic Hand Controller

Universal hand controller for Unitree, Tesla Optimus, and generic servo-based robotic hands. Control your robotic hand with pre-defined gestures, custom sequences, and a web interface.

## Features

- **Multi-hardware support**: Unitree, Tesla Optimus, generic servos (MG996R, DS3218, etc.)
- **Gesture library**: Thumbs up, peace sign, wave, OK sign, rock & roll, and more
- **Serial communication**: Reliable USB serial with auto-detection, queuing, checksums
- **Web UI**: Real-time control interface at localhost:5000
- **Extensible**: Add custom gestures and hardware drivers easily

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install package (editable for development)
pip install -e .

# 3. Configure hardware in config.json
# Edit "hardware.type" and "hardware.serial_port"

# 4. Run basic example
python examples/basic_usage.py

# 5. Test hardware detection
python examples/test_hardware.py

# 6. Start web interface
python web_ui/app.py
```

## Project Structure

```
├── robotic_hand_controller/   # Main package
│   ├── drivers/                # Hardware drivers
│   │   ├── base_driver.py      # Abstract HAL
│   │   ├── unitree_driver.py
│   │   ├── generic_servo_driver.py
│   │   └── tesla_driver.py
│   ├── communication/         # Serial handler
│   ├── gestures.py            # Gesture library
│   ├── config_loader.py
│   └── robotic_hand_controller.py
├── examples/                  # Usage examples
├── web_ui/                    # Flask web interface
├── tests/                     # Pytest tests
└── config.json                # Configuration
```

## Usage

```python
from robotic_hand_controller import RoboticHandController

with RoboticHandController() as controller:
    controller.execute_gesture("thumbs_up")
    controller.execute_sequence(["open_hand", "wave", "peace_sign"])
```

## Documentation

- [INSTALLATION.md](INSTALLATION.md) - Detailed setup
- [API.md](API.md) - API reference
- [HARDWARE.md](HARDWARE.md) - Hardware guides
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues
- [CALIBRATION.md](CALIBRATION.md) - Joint calibration

## License

MIT
