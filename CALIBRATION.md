# Joint Calibration

Calibration adjusts for mechanical differences between hands.

## Procedure

1. **Run reference**: `python examples/calibration.py` to see default positions

2. **Execute gesture**: Run a gesture and observe actual positions

3. **Add offsets**: In config.json, under `joint_calibration`:

```json
{
  "joint_calibration": {
    "thumb_base": 5,
    "index_base": -3
  }
}
```

Positive offset = joint moves further in positive direction.

4. **Restart**: Apply config and restart controller

## Supported Joints

- thumb_base, thumb_mid, thumb_tip
- index_base, index_mid, index_tip
- middle_base, middle_mid, middle_tip
- ring_base, ring_mid, ring_tip
- pinky_base, pinky_mid, pinky_tip
- wrist_pitch, wrist_roll

## Safety Limits

Calibration does not override safety limits. See `safety.position_limits` in config.json.
