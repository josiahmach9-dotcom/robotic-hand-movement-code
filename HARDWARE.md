# Hardware Guide

## Supported Hardware

### 1. Generic Servo (Arduino/Raspberry Pi)

**Compatible servos**: MG996R, DS3218, SG90, etc.

**Setup**:
- Connect servos to PWM pins
- Upload serial protocol firmware to Arduino (or use Pi GPIO)
- Protocol: JSON over serial, e.g. `{"cmd":"set_servo","id":0,"position":90,"speed":50}`

**Config**: `"type": "generic"` in config.json

### 2. Unitree Hand

**Connection**: USB serial
**Protocol**: JSON commands
**Position ranges**:
- Thumb: -30° to 45°
- Fingers: 0° to 90°
- Wrist: -45° to 45°

**Config**: `"type": "unitree"` (use UnitreeHandDriver)

### 3. Tesla Optimus

**Connection**: Tesla API (when available) or serial fallback
**Actuators**: 16
**Note**: API endpoint placeholder; use generic fallback for development.

**Config**: `"type": "tesla"` (use TeslaOptimusDriver)

## Serial Protocol (Generic)

### Commands (JSON, newline-terminated)

```json
{"cmd": "init", "servos": 17}
{"cmd": "set_servo", "id": 0, "position": 90, "speed": 50}
{"cmd": "set_servos", "servos": [{"id": 0, "position": 45}, ...], "speed": 50}
{"cmd": "get_positions"}
{"cmd": "emergency_stop"}
```

### Joint Mapping (Generic)

| Index | Joint      |
|-------|------------|
| 0     | thumb_base |
| 1     | thumb_mid  |
| 2     | thumb_tip  |
| 3-5   | index_*    |
| 6-8   | middle_*   |
| 9-11  | ring_*     |
| 12-14 | pinky_*    |
| 15-16 | wrist_*    |

## Wiring (Arduino Example)

```
Servo 0 (thumb_base) -> Pin 3
Servo 1 (thumb_mid)  -> Pin 4
...
USB                  -> Computer
```

Ensure common ground between Arduino and power supply.
