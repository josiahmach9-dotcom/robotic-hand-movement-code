# API Reference

## RoboticHandController

Main high-level controller class.

### `__init__(driver, config=None, logger=None)`
- `driver`: Hardware driver instance (GenericServoDriver, UnitreeHandDriver, etc.)
- `config`: Optional ConfigManager
- `logger`: Optional logging.Logger

### `initialize() -> bool`
Connect to hardware. Returns True on success.

### `shutdown() -> None`
Disconnect and release resources.

### `execute_gesture(gesture, speed=None, hold_time=None) -> bool`
Execute single gesture. `gesture` can be name (str) or position dict.

### `execute_sequence(gesture_names, speed=None, hold_time=None, pause_between=0.5) -> bool`
Execute list of gestures in order.

### `execute_wave(steps=10, hold_time=0.5) -> bool`
Execute wave gesture (multi-step).

### `get_status() -> dict`
Returns: `{initialized, connected, driver_status, positions}`

### `emergency_stop() -> None`
Immediately halt all motion.

---

## HandGestures

Static gesture definitions.

### Single-pose gestures (return `Dict[str, float]`)
- `open_hand()`
- `closed_fist()`
- `thumbs_up()`
- `thumbs_down()`
- `peace_sign()`
- `ok_sign()`
- `point()`
- `rock_n_roll()`

### Multi-step
- `wave(steps=10) -> List[Dict[str, float]]`

### `get_all_gestures() -> Dict[str, Dict[str, float]]`
Returns map of gesture name to positions.

---

## RoboticHandDriver (Abstract Base)

### `connect() -> bool`
### `disconnect() -> None`
### `set_joint_position(joint_name, position) -> bool`
### `set_positions(positions) -> bool`
### `get_all_positions() -> Optional[Dict[str, float]]`
### `emergency_stop() -> None`

---

## ConfigManager

### Properties
- `hardware_type`, `serial_port`, `baudrate`
- `default_speed`, `hold_time`, `interpolation_steps`
- `calibration`, `safety_limits`

### `get(key, default=None)`
Dot-notation: `config.get("hardware.serial_port")`

### `get_calibration_offset(joint_name) -> float`

---

## SerialCommunication

### `list_ports() -> List[str]`
### `detect_port() -> Optional[str]`
### `connect(port=None) -> bool`
### `disconnect() -> None`
### `write(data) -> bool`
### `write_json(obj) -> bool`
### `read_line() -> Optional[str]`
### `read_json() -> Optional[dict]`
