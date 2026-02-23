# Troubleshooting

## Connection Issues

### "Permission denied" on Linux

```bash
sudo usermod -a -G dialout $USER
# Log out and log back in
```

Or run with `sudo` (not recommended for development).

### Port not found

1. Run `python examples/test_hardware.py` to list ports
2. Check Device Manager (Windows) or `ls /dev/tty*` (Linux/macOS)
3. Ensure USB cable is connected and hand is powered
4. Try different USB port

### Port in use

Another process may be using the port. Close other serial monitors (Arduino IDE, etc.) or kill the process.

## Gesture Issues

### Gestures don't execute

- Verify connection: `controller.get_status()`
- Check config.json `hardware.type` matches your hardware
- Ensure baudrate matches your controller (typically 115200)

### Wrong positions / jittery motion

- Run calibration: `python examples/calibration.py`
- Adjust `calibration` offsets in config.json
- Reduce speed for smoother motion

### Wave gesture doesn't work

Wave returns a sequence. Ensure `interpolate_motion=True` (default) for smooth execution.

## Web UI Issues

### Can't connect from web UI

- Ensure controller is initialized: Click "Connect" first
- Check browser console for errors
- Verify Flask is running: `python web_ui/app.py`

### Emergency stop not responding

Emergency stop sends command immediately. If hardware doesn't support it, the driver may not have an implementation. Check driver documentation.

## Testing Without Hardware

Use mocked drivers in tests. The examples will fail without real hardware but the test suite can run:

```bash
pytest tests/ -v
```

## Getting Help

1. Run `python examples/test_hardware.py` and share output
2. Check config.json
3. Enable debug logging: `logging.basicConfig(level=logging.DEBUG)`
