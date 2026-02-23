# Troubleshooting

## Connection Issues

### "Permission denied" on /dev/ttyUSB0

**Linux**: Add user to dialout group:
```bash
sudo usermod -a -G dialout $USER
```
Log out and back in.

**Temporary**: `sudo chmod 666 /dev/ttyUSB0`

### Port not found

- Verify USB cable is connected
- Check `ls /dev/ttyUSB*` (Linux) or Device Manager (Windows)
- Install USB-serial driver (CH340, CP2102, FTDI)
- Run `python examples/test_hardware.py` to list ports

### Connection timeout

- Increase `timeout` in config.json
- Check baudrate matches hardware (typically 115200)
- Try different USB port

## Gesture Issues

### Gestures execute too fast/slow

- Adjust `default_speed` in config.json (10-100)
- Adjust `hold_time` for each gesture
- For generic servo: ensure controller firmware supports speed parameter

### Wrong positions

- Run calibration: `python examples/calibration.py`
- Edit `calibration` section in config.json
- Check mechanical limits of your hardware

## Emergency Stop

- Press emergency stop in web UI
- Or call `controller.emergency_stop()` in code
- On generic hardware: ensure firmware implements emergency_stop (release servos)

## Testing Without Hardware

- Examples will fail to connect but gesture generation works
- Use mocks in tests: `pytest tests/ -v`
- Web UI can run; connect button will fail without hardware
