# Hardware Guides

## Supported Hardware

### 1. Generic Servo (Arduino/Raspberry Pi)

**Compatible servos**: MG996R, DS3218, SG90, etc.

**Protocol**: ASCII over serial. Commands:
- Single: `S<index>,<position>,<speed>\n`
- Batch: `B<idx1>:<pos1>,<idx2>:<pos2>,...\n`
- Emergency: `E\n`

**Wiring**: Connect servo controller (e.g., Arduino with Servo library) to USB. Flash controller firmware that parses these commands.

**config.json**:
```json
"hardware": {
  "type": "generic",
  "serial_port": "/dev/ttyUSB0",
  "baudrate": 115200
}
```

### 2. Unitree Hand

**Protocol**: JSON over serial. Commands include `set_positions`, `get_feedback`, `emergency_stop`.

**Position ranges**:
- Thumb: -30° to 45°
- Fingers: 0° to 90°
- Wrist: -45° to 45°

**config.json**:
```json
"hardware": {
  "type": "unitree",
  "serial_port": "/dev/ttyUSB0",
  "baudrate": 115200
}
```

### 3. Tesla Optimus

**Status**: Uses generic servo fallback. Tesla API integration documented for when proprietary protocol becomes available.

**config.json**:
```json
"hardware": {
  "type": "tesla",
  "serial_port": "/dev/ttyUSB0",
  "baudrate": 115200
}
```

## Joint Mapping

| Joint        | Servo Index (Generic) |
|-------------|------------------------|
| thumb_base  | 0                      |
| thumb_mid   | 1                      |
| thumb_tip   | 2                      |
| index_base  | 3                      |
| ...         | ...                    |
| wrist_rotate| 15                     |
| wrist_flex  | 16                     |

## Adding Custom Hardware

1. Create `drivers/my_driver.py`
2. Inherit from `RoboticHandDriver`
3. Implement `connect`, `disconnect`, `set_joint_position`, `get_all_positions`, `emergency_stop`
4. Register in config and driver factory in `robotic_hand_controller.py`
