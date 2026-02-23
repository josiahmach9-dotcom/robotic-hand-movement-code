"""
Web-based control interface for robotic hand.
Flask server on localhost:5000 with real-time gesture controls.
"""

import json
import logging
import threading
from pathlib import Path
from typing import Optional

from flask import Flask, render_template_string, request, jsonify

# Add parent to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from robotic_hand_controller import RoboticHandController
from robotic_hand_controller.drivers import GenericServoDriver
from robotic_hand_controller.config_loader import ConfigManager
from robotic_hand_controller.gestures import HandGestures

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

# Global controller (initialized on first connect)
_controller: Optional[RoboticHandController] = None
_lock = threading.Lock()
_execution_log: list = []


def get_controller() -> Optional[RoboticHandController]:
    return _controller


def set_controller(c: Optional[RoboticHandController]) -> None:
    global _controller
    with _lock:
        _controller = c


def log_msg(msg: str) -> None:
    global _execution_log
    _execution_log.append(msg)
    if len(_execution_log) > 50:
        _execution_log.pop(0)


HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Robotic Hand Controller</title>
    <style>
        :root {
            --bg: #0f0f12;
            --surface: #1a1a20;
            --accent: #00d4aa;
            --danger: #ff4757;
            --text: #e8e8ed;
            --muted: #6b6b7b;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'JetBrains Mono', 'SF Mono', monospace;
            background: var(--bg);
            color: var(--text);
            min-height: 100vh;
            padding: 2rem;
        }
        h1 {
            font-size: 1.5rem;
            margin-bottom: 1.5rem;
            color: var(--accent);
        }
        .status {
            display: inline-flex;
            align-items: center;
            gap: 0.5rem;
            padding: 0.5rem 1rem;
            background: var(--surface);
            border-radius: 8px;
            margin-bottom: 1.5rem;
        }
        .status-dot {
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: var(--muted);
        }
        .status-dot.connected { background: var(--accent); }
        .status-dot.error { background: var(--danger); }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
            gap: 0.75rem;
            margin-bottom: 1.5rem;
        }
        .btn {
            padding: 0.75rem 1rem;
            border: 1px solid var(--accent);
            background: transparent;
            color: var(--accent);
            border-radius: 8px;
            cursor: pointer;
            font-family: inherit;
            font-size: 0.9rem;
            transition: all 0.2s;
        }
        .btn:hover {
            background: var(--accent);
            color: var(--bg);
        }
        .btn:disabled { opacity: 0.5; cursor: not-allowed; }
        .btn-danger {
            border-color: var(--danger);
            color: var(--danger);
        }
        .btn-danger:hover { background: var(--danger); color: white; }
        .controls {
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
            flex-wrap: wrap;
        }
        .control-group {
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }
        .control-group label { font-size: 0.8rem; color: var(--muted); }
        input[type="range"] {
            width: 150px;
            accent-color: var(--accent);
        }
        .log {
            background: var(--surface);
            border-radius: 8px;
            padding: 1rem;
            font-size: 0.85rem;
            max-height: 200px;
            overflow-y: auto;
        }
        .log-entry { margin-bottom: 0.25rem; color: var(--muted); }
        .preview {
            margin-top: 1rem;
            padding: 1rem;
            background: var(--surface);
            border-radius: 8px;
            font-size: 0.8rem;
            color: var(--muted);
        }
    </style>
</head>
<body>
    <h1>Robotic Hand Controller</h1>
    <div class="status">
        <span class="status-dot" id="statusDot"></span>
        <span id="statusText">Disconnected</span>
    </div>

    <div class="controls">
        <div class="control-group">
            <label>Speed (%)</label>
            <input type="range" id="speed" min="10" max="100" value="50">
            <span id="speedVal">50%</span>
        </div>
        <div class="control-group">
            <label>Hold Time (s)</label>
            <input type="range" id="holdTime" min="0" max="3" step="0.1" value="1">
            <span id="holdVal">1.0s</span>
        </div>
        <button class="btn" id="connectBtn">Connect</button>
        <button class="btn btn-danger" id="stopBtn" disabled>Emergency Stop</button>
    </div>

    <div class="grid" id="gestureGrid"></div>

    <div class="preview">
        <strong>Gesture:</strong> <span id="previewName">-</span>
    </div>

    <h2 style="margin-top: 1.5rem; font-size: 1rem;">Execution Log</h2>
    <div class="log" id="log"></div>

    <script>
        const gestures = ['open_hand', 'closed_fist', 'thumbs_up', 'thumbs_down',
            'peace_sign', 'ok_sign', 'point', 'rock_n_roll', 'wave'];
        const grid = document.getElementById('gestureGrid');
        gestures.forEach(g => {
            const btn = document.createElement('button');
            btn.className = 'btn';
            btn.textContent = g.replace(/_/g, ' ');
            btn.onclick = () => executeGesture(g);
            grid.appendChild(btn);
        });

        document.getElementById('speed').oninput = e => {
            document.getElementById('speedVal').textContent = e.target.value + '%';
        };
        document.getElementById('holdTime').oninput = e => {
            document.getElementById('holdVal').textContent = e.target.value + 's';
        };

        async function connect() {
            const res = await fetch('/api/connect', { method: 'POST' });
            const data = await res.json();
            updateStatus(data.connected);
            if (data.connected) {
                document.getElementById('connectBtn').textContent = 'Disconnect';
                document.getElementById('connectBtn').onclick = disconnect;
                document.getElementById('stopBtn').disabled = false;
            }
        }
        async function disconnect() {
            await fetch('/api/disconnect', { method: 'POST' });
            updateStatus(false);
            document.getElementById('connectBtn').textContent = 'Connect';
            document.getElementById('connectBtn').onclick = connect;
            document.getElementById('stopBtn').disabled = true;
        }
        async function executeGesture(name) {
            document.getElementById('previewName').textContent = name;
            const speed = document.getElementById('speed').value / 100;
            const hold = parseFloat(document.getElementById('holdTime').value);
            const res = await fetch('/api/gesture', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ gesture: name, speed, hold_time: hold })
            });
            const data = await res.json();
            if (!data.success) alert(data.error || 'Failed');
            refreshLog();
        }
        document.getElementById('stopBtn').onclick = async () => {
            await fetch('/api/emergency_stop', { method: 'POST' });
            refreshLog();
        };

        function updateStatus(connected) {
            const dot = document.getElementById('statusDot');
            const text = document.getElementById('statusText');
            dot.className = 'status-dot ' + (connected ? 'connected' : '');
            text.textContent = connected ? 'Connected' : 'Disconnected';
            grid.querySelectorAll('.btn').forEach(b => {
                b.disabled = !connected;
            });
        }
        async function refreshLog() {
            const res = await fetch('/api/log');
            const data = await res.json();
            document.getElementById('log').innerHTML = data.log.map(e =>
                `<div class="log-entry">${e}</div>`
            ).join('');
        }
        async function refreshStatus() {
            const res = await fetch('/api/status');
            const data = await res.json();
            updateStatus(data.connected);
            refreshLog();
        }
        setInterval(refreshStatus, 2000);
        refreshStatus();
    </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/status")
def api_status():
    c = get_controller()
    return jsonify({
        "connected": c is not None and c.get_status().value == "connected",
        "status": c.get_status().value if c else "disconnected",
    })


@app.route("/api/connect", methods=["POST"])
def api_connect():
    global _controller
    with _lock:
        if _controller is not None and _controller.get_status().value == "connected":
            return jsonify({"connected": True})
        config = ConfigManager()
        driver = GenericServoDriver(
            port=config.serial_port,
            baudrate=config.baudrate,
            speed_percent=config.default_speed,
        )
        _controller = RoboticHandController(driver=driver, config=config)
        if _controller.initialize():
            log_msg("Connected")
            return jsonify({"connected": True})
        _controller = None
        log_msg("Connection failed")
        return jsonify({"connected": False, "error": "Connection failed"})


@app.route("/api/disconnect", methods=["POST"])
def api_disconnect():
    global _controller
    with _lock:
        if _controller:
            _controller.shutdown()
            _controller = None
            log_msg("Disconnected")
    return jsonify({"ok": True})


@app.route("/api/gesture", methods=["POST"])
def api_gesture():
    c = get_controller()
    if not c or c.get_status().value != "connected":
        return jsonify({"success": False, "error": "Not connected"})
    data = request.get_json() or {}
    gesture = data.get("gesture", "open_hand")
    speed = data.get("speed")
    hold_time = data.get("hold_time")
    try:
        c.execute_gesture(gesture, speed=speed, hold_time=hold_time)
        log_msg(f"Executed: {gesture}")
        return jsonify({"success": True})
    except Exception as e:
        log_msg(f"Error: {e}")
        return jsonify({"success": False, "error": str(e)})


@app.route("/api/emergency_stop", methods=["POST"])
def api_emergency_stop():
    c = get_controller()
    if c:
        c.emergency_stop()
        log_msg("Emergency stop")
    return jsonify({"ok": True})


@app.route("/api/log")
def api_log():
    return jsonify({"log": _execution_log})


def main():
    logging.basicConfig(level=logging.INFO)
    print("Starting web UI at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)


if __name__ == "__main__":
    main()
