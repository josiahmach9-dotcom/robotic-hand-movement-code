# Hardware Guides

## Supported Hardware

### 1. Generic Servo (MG996R, DS3218, etc.)

- **Protocol**: PWM over serial (binary)
- **Servos**: Up to 20
- **Range**: 0-180 degrees
- **Connectors**: Arduino, Raspberry Pi, USB-serial adapters

**Configuration**: Set `hardware.type` to `generic` in config.json.

### 2. Unitree Hand

- **Protocol**: JSON over USB serial
- **Joints**: 17 (5 fingers × 3 + 2 wrist)
- **Thumb range**: -30° to 45°
- **Finger range**: 0° to 90°

**Configuration**: Set `hardware.type` to `unitree`.

### 3. Tesla Optimus

- **Protocol**: Tesla API (when available) or generic fallback
- **Actuators**: 16
- **Features**: Smooth motion, telemetry

**Configuration**: Set `hardware.type` to `tesla`. Optionally set `api_key` for Tesla API.

---

## Wiring (Generic Servo)

```
[USB] → [Serial Adapter] → [Servo Controller] → [Servos]
         (e.g. CH340)       (Arduino, etc.)      (PWM)
```

Typical serial baudrate: 115200.

---

## Port Detection

| OS | Common Ports |
|----|---------------|
| Linux | `/dev/ttyUSB0`, `/dev/ttyACM0` |
| macOS | `/dev/tty.usbserial-*`, `/dev/cu.usbmodem*` |
| Windows | `COM3`, `COM4`, etc. |

Run `python examples/test_hardware.py` to list available ports.
