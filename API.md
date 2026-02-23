# API Reference

## RoboticHandController

Main controller class.

### `__init__(driver, config=None, logger=None)`

- **driver**: `RoboticHandDriver` instance (Unitree, Generic, or Tesla)
- **config**: Optional `ConfigManager`
- **logger**: Optional `logging.Logger`

### Methods

| Method | Description |
|--------|-------------|
| `initialize()` | Connect to hand. Returns `bool`. |
| `shutdown()` | Disconnect. Returns `bool`. |
| `execute_gesture(gesture, speed=None, hold_time=None, interpolate=True)` | Execute single gesture. |
| `execute_sequence(gestures, speed=None, hold_time=None, pause_between=0.5)` | Execute gesture list. |
| `set_speed(speed)` | Set motion speed 0-1. |
| `emergency_stop()` | Stop all motion. |
| `get_status()` | Return `HandStatus`. |
| `get_positions()` | Return joint positions dict. |

---

## RoboticHandDriver (Base)

Abstract base class for hardware drivers.

### Methods

| Method | Description |
|--------|-------------|
| `connect(**kwargs)` | Connect. Returns `bool`. |
| `disconnect()` | Disconnect. Returns `bool`. |
| `set_joint_position(joint, position)` | Set single joint (degrees). |
| `set_positions(positions)` | Set multiple joints. |
| `get_all_positions()` | Get current positions. |
| `emergency_stop()` | Emergency stop. |

---

## JointName (Enum)

Joint identifiers:

- `THUMB_BASE`, `THUMB_MID`, `THUMB_TIP`
- `INDEX_BASE`, `INDEX_MID`, `INDEX_TIP`
- `MIDDLE_BASE`, `MIDDLE_MID`, `MIDDLE_TIP`
- `RING_BASE`, `RING_MID`, `RING_TIP`
- `PINKY_BASE`, `PINKY_MID`, `PINKY_TIP`
- `WRIST_PITCH`, `WRIST_ROLL`

---

## HandGestures

Static gesture methods. Each returns `Dict[JointName, float]` except `wave()`.

| Method | Returns |
|--------|---------|
| `open_hand()` | All extended |
| `closed_fist()` | All flexed |
| `thumbs_up()` | Thumb up |
| `thumbs_down()` | Thumb down |
| `peace_sign()` | Index + middle |
| `ok_sign()` | Thumb + index O |
| `point()` | Index only |
| `rock_n_roll()` | Index + pinky |
| `wave()` | List of position dicts |
| `interpolate(start, end, steps=10)` | Interpolated sequence |
| `list_gestures()` | Gesture names |
| `get_gesture(name)` | Positions by name |

---

## ConfigManager

Configuration access.

### Properties

- `hardware_type`, `serial_port`, `baudrate`, `timeout`
- `default_speed`, `hold_time`, `interpolation_steps`
- `joint_calibration`, `safety_limits`

### Methods

- `load(path=None)` - Reload config
- `get(key, default)` - Get nested value (e.g. `"hardware.baudrate"`)

---

## SerialCommunication

Low-level serial handler.

### Methods

- `connect(port=None, baudrate=None)` - Open connection
- `disconnect()` - Close connection
- `write_ascii(message)` - Send ASCII/JSON
- `write_binary(data, with_checksum=True)` - Send binary
- `read_ascii(timeout=None)` - Read line
- `read_json(timeout=None)` - Read and parse JSON
- `send_command(cmd, expect_response=False)` - Send JSON command

### Static

- `list_ports()` - Enumerate serial ports
- `auto_detect_port()` - Auto-detect likely port
