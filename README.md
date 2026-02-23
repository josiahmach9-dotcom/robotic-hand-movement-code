# Robotic Hand Controller

Universal AI-powered hand control system for Unitree, Tesla Optimus, and generic servo-based robotic hands.

## Features

- **Universal hardware support**: Unitree, Tesla Optimus, generic servos (MG996R, DS3218, etc.)
- **Gesture library**: thumbs up, peace sign, wave, rock & roll, and more
- **Serial communication**: Reliable USB serial with auto port detection
- **Web interface**: Real-time control via browser
- **Modular & extensible**: Easy to add new drivers and gestures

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
```

## Project Structure

```
├── robotic_hand_controller/   # Main package
│   ├── drivers/               # Hardware drivers
│   │   ├── base_driver.py     # Abstract HAL
│   │   ├── unitree_driver.py
│   │   ├── generic_servo_driver.py
│   │   └── tesla_driver.py
│   ├── communication/         # Serial handler
│   ├── gestures.py            # Gesture library
│   ├── config_loader.py
│   └── robotic_hand_controller.py
├── config.json                # Configuration
├── examples/                  # Example scripts
├── web_ui/                    # Flask web interface
└── tests/                     # Unit tests
```

## Configuration

Edit `config.json` to set:

- **hardware.type**: `unitree`, `tesla`, or `generic`
- **hardware.serial_port**: e.g. `/dev/ttyUSB0` or `COM3`
- **hardware.baudrate**: typically `115200`
- **gestures.default_speed**: 0-100
- **gestures.hold_time**: seconds to hold each gesture

## Gestures

| Gesture      | Description                    |
|-------------|--------------------------------|
| open_hand   | All fingers extended           |
| closed_fist | All fingers flexed             |
| thumbs_up   | Thumb up, fingers closed       |
| thumbs_down | Thumb down                     |
| peace_sign  | Index and middle extended      |
| ok_sign     | Thumb and index touching       |
| point       | Only index extended            |
| rock_n_roll | Index and pinky extended       |
| wave        | Wrist rotation sequence        |

## Documentation

- [INSTALLATION.md](INSTALLATION.md) - Detailed setup
- [API.md](API.md) - API reference
- [HARDWARE.md](HARDWARE.md) - Hardware guides
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Common issues
- [CALIBRATION.md](CALIBRATION.md) - Joint calibration

## License

MIT
