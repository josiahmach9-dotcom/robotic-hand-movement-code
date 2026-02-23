# API Reference

## RoboticHandController

Main controller class for robotic hand operations.

### Constructor

```python
RoboticHandController(driver=None, config=None)
```

- `driver`: Optional `RoboticHandDriver` instance. If None, created from config.
- `config`: Optional `ConfigManager`. If None, loads from config.json.

### Methods

#### initialize(port=None, **kwargs) -> bool

Connect to the robotic hand. Returns True on success.

#### shutdown() -> bool

Safely disconnect. Returns True on success.

#### execute_gesture(gesture, speed=None, hold_time=None, interpolate_motion=True) -> bool

Execute a gesture. `gesture` can be:
- String: Gesture name ("thumbs_up", "peace_sign", etc.)
- Dict: Single frame of joint positions
- List[Dict]: Sequence of frames

#### execute_sequence(gestures, speed=None, hold_time=None, pause_between=0.5) -> bool

Execute multiple gestures in sequence.

#### emergency_stop() -> bool

Immediately stop all motion.

#### get_status() -> Dict

Return controller and hardware status.

---

## RoboticHandDriver (Abstract Base)

### Methods (implement in subclasses)

- `connect(**kwargs) -> bool`
- `disconnect() -> bool`
- `set_joint_position(joint_name, position) -> bool`
- `get_all_positions() -> Optional[Dict[JointName, float]]`
- `emergency_stop() -> bool`

### JointName Enum

17 joints: `THUMB_BASE`, `THUMB_MID`, `THUMB_TIP`, `INDEX_BASE`, `INDEX_MID`, `INDEX_TIP`, `MIDDLE_*`, `RING_*`, `PINKY_*`, `WRIST_ROTATE`, `WRIST_FLEX`.

---

## HandGestures

Static gesture methods. All return `Dict[JointName, float]` except `wave()` which returns `List[Dict]`.

- `open_hand()`
- `closed_fist()`
- `thumbs_up()`
- `thumbs_down()`
- `peace_sign()`
- `ok_sign()`
- `point()`
- `rock_n_roll()`
- `wave()` - Returns sequence
- `pinch()`
- `get_gesture(name)` - Lookup by name

---

## SerialCommunication

- `list_available_ports() -> List[dict]`
- `detect_port(patterns=None) -> Optional[str]`
- `connect(port=None) -> bool`
- `disconnect() -> bool`
- `send_ascii(message) -> bool`
- `send_json(obj) -> bool`
- `read_ascii(timeout=None) -> Optional[str]`
- `read_json(timeout=None) -> Optional[dict]`

---

## ConfigManager

- `hardware_type` - "unitree", "tesla", "generic"
- `serial_port` - Port path
- `baudrate` - Baud rate
- `default_speed` - 10-100
- `hold_time` - Seconds
- `calibration` - Offset dict
- `get(key, default)` - Dot-notation access
