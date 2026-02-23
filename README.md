# Robotic Hand Controller

Universal AI-powered hand control system for Unitree, Tesla Optimus, and generic servo hardware.

## Features

- **Multi-hardware support**: Unitree, Tesla Optimus, generic PWM servos (MG996R, DS3218, etc.)
- **Gesture library**: thumbs up, peace sign, wave, rock & roll, and more
- **Serial communication**: Reliable USB serial with auto port detection
- **Web interface**: Real-time control via browser (Flask)
- **Modular design**: Easy to extend with new hardware or gestures

## Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Install package (editable for development)
pip install -e .

# 3. Run basic example
python examples/basic_usage.py

# 4. Test hardware connection
python examples/test_hardware.py

# 5. Start web interface
python web_ui/app.py
# Open http://localhost:5000
```

## Project Structure

```
.
├── robotic_hand_controller/   # Main package
│   ├── controller.py          # Main controller
│   ├── gestures.py            # Gesture library
│   ├── config_loader.py       # Config management
│   ├── drivers/               # Hardware drivers
│   │   ├── base_driver.py    # Abstract HAL
│   │   ├── unitree_driver.py
│   │   ├── generic_servo_driver.py
│   │   └── tesla_driver.py
│   └── communication/         # Serial handling
├── web_ui/                    # Flask web interface
├── examples/                  # Usage examples
├── tests/                     # Pytest tests
└── config.json                # Configuration
```

## Usage

```python
from robotic_hand_controller import RoboticHandController
from robotic_hand_controller.drivers import GenericServoDriver

driver = GenericServoDriver(port="/dev/ttyUSB0")
controller = RoboticHandController(driver)

with controller:
    controller.execute_gesture("thumbs_up")
    controller.execute_sequence(["open_hand", "closed_fist", "point"])
```

## Configuration

Edit `config.json` to set:
- Hardware type (unitree, tesla, generic)
- Serial port and baudrate
- Gesture speed and hold time
- Joint calibration offsets
- Safety limits

## Documentation

- [INSTALLATION.md](INSTALLATION.md) - Detailed setup
- [API.md](API.md) - API reference
- [HARDWARE.md](HARDWARE.md) - Hardware guides
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues
- [CALIBRATION.md](CALIBRATION.md) - Calibration procedures

## License

MIT
