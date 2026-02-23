# Troubleshooting

## Connection Issues

### "Permission denied" on Linux

Add user to dialout group:

```bash
sudo usermod -aG dialout $USER
```

Log out and back in.

### "No serial ports found"

- Ensure USB cable is connected
- Check `ls /dev/ttyUSB*` or `ls /dev/ttyACM*` (Linux)
- Install drivers for your USB-serial adapter (e.g. CH340)

### "Connection failed"

- Verify correct port in config.json
- Try different baudrate (115200 is common)
- Ensure no other program is using the port (e.g. Arduino IDE)

---

## Gesture Issues

### Gestures execute too fast/slow

- Adjust `default_speed` in config.json (10-100)
- Use `controller.set_speed(0.5)` for 50%

### Wrong positions

- Run calibration: `python examples/calibration.py`
- Add offsets to `joint_calibration` in config.json

---

## Web UI Issues

### "Not connected" in web UI

- Click Connect button
- Check serial port is correct in config.json
- Check browser console for errors

### Port 5000 in use

```bash
# Use different port
python -c "from web_ui.app import app; app.run(port=5001)"
```

---

## Emergency Stop

If the hand moves unexpectedly:

1. Press Emergency Stop in web UI, or
2. Call `controller.emergency_stop()` in code
3. Disconnect power if physical stop needed
