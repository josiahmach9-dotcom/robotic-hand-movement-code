# Joint Calibration

Calibration offsets compensate for mechanical variations and mounting differences.

## Procedure

1. **Run calibration script**:
   ```bash
   python examples/calibration.py
   ```

2. **Observe behavior**: Watch each finger as it moves. Note any joints that:
   - Don't reach full open/closed
   - Overshoot
   - Have asymmetric range

3. **Edit config.json**: Add offsets in the `calibration` section:

```json
"calibration": {
  "thumb_base_offset": 5,
  "thumb_mid_offset": -3,
  "index_base_offset": 0,
  ...
}
```

4. **Positive offset**: Adds degrees to commanded position (e.g., opens more)
5. **Negative offset**: Subtracts (e.g., closes more)

## Per-Joint Offsets

| Key                | Joint        |
|--------------------|--------------|
| thumb_base_offset  | Thumb base   |
| thumb_mid_offset  | Thumb middle |
| thumb_tip_offset  | Thumb tip    |
| index_base_offset | Index base   |
| ...                | ...          |
| wrist_rotate_offset| Wrist rotate |
| wrist_flex_offset | Wrist flex   |

## Tips

- Start with small offsets (±5°)
- Calibrate one joint at a time
- Re-run calibration.py after each change
- Save working config as backup

## Hardware Limits

Some drivers (e.g., Unitree) have built-in limits. Offsets are applied before sending to hardware, so ensure final values stay within hardware limits.
