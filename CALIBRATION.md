# Calibration Guide

## Overview

Calibration offsets compensate for mechanical variations. Values in `config.json` are added to gesture positions.

## Procedure

1. **Open hand baseline**: Power on, run `open_hand`. All joints should be at 0°.
2. **Observe**: Note any fingers that are misaligned.
3. **Adjust**: Add offset in config.json. Positive = more flexion, negative = more extension.

## Example config.json calibration

```json
{
  "calibration": {
    "thumb_base": 5,
    "index_base": -3,
    "middle_mid": 2
  }
}
```

## Per-Joint Notes

- **Thumb**: Often needs largest offsets (opposition axis)
- **Fingers**: Base joints affect overall curl
- **Wrist**: Affects wave and orientation

## Running Calibration Script

```bash
python examples/calibration.py
```

Shows current calibration values. Edit config.json manually to change.

## Limits

Ensure calibrated positions stay within hardware limits:
- Generic: 0-180°
- Unitree thumb: -30 to 45°
- Unitree fingers: 0 to 90°
