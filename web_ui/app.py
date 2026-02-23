"""
Web-based control interface for robotic hand.

Flask server on localhost:5000 with real-time gesture buttons,
speed/hold-time sliders, connection status, execution log, and emergency stop.
"""

import json
import logging
import sys
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
app.config["JSONIFY_PRETTYPRINT_REGULAR"] = True

# Global controller reference (lazy init)
_controller = None
_driver = None
_execution_log = []


def get_controller():
    """Get or create controller instance."""
    global _controller, _driver
    if _controller is None:
        from robotic_hand_controller import create_driver, RoboticHandController
        from robotic_hand_controller.config_loader import ConfigManager
        
        config = ConfigManager()
        _driver = create_driver(config)
        _controller = RoboticHandController(_driver, config=config)
    return _controller


def log_message(msg: str):
    """Append to execution log."""
    _execution_log.append(msg)
    if len(_execution_log) > 100:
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
            --accent-dim: #00a080;
            --danger: #ff4757;
            --text: #e8e8ed;
            --text-muted: #888;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: 'JetBrains Mono', 'Fira Code', monospace;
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
        .status-bar {
            display: flex;
            align-items: center;
            gap: 1rem;
            margin-bottom: 2rem;
            padding: 1rem;
            background: var(--surface);
            border-radius: 8px;
        }
        .status-dot {
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: var(--danger);
            animation: pulse 2s infinite;
        }
        .status-dot.connected { background: var(--accent); }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        .gestures {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
            gap: 0.75rem;
            margin-bottom: 2rem;
        }
        .gesture-btn {
            padding: 1rem;
            background: var(--surface);
            border: 1px solid #333;
            border-radius: 8px;
            color: var(--text);
            cursor: pointer;
            font-size: 0.9rem;
            transition: all 0.2s;
        }
        .gesture-btn:hover {
            border-color: var(--accent);
            background: rgba(0, 212, 170, 0.1);
        }
        .gesture-btn:active { transform: scale(0.98); }
        .controls {
            display: flex;
            gap: 2rem;
            margin-bottom: 2rem;
            flex-wrap: wrap;
        }
        .control-group {
            display: flex;
            flex-direction: column;
            gap: 0.5rem;
        }
        .control-group label {
            font-size: 0.85rem;
            color: var(--text-muted);
        }
        input[type="range"] {
            width: 200px;
            accent-color: var(--accent);
        }
        .emergency {
            padding: 1rem 2rem;
            background: var(--danger);
            border: none;
            border-radius: 8px;
            color: white;
            font-weight: bold;
            cursor: pointer;
            font-size: 1rem;
        }
        .emergency:hover { filter: brightness(1.1); }
        .log {
            background: var(--surface);
            border-radius: 8px;
            padding: 1rem;
            height: 200px;
            overflow-y: auto;
            font-size: 0.8rem;
            font-family: monospace;
        }
        .log-line { margin-bottom: 0.25rem; }
    </style>
</head>
<body>
    <h1>🤖 Robotic Hand Controller</h1>
    
    <div class="status-bar">
        <span class="status-dot" id="statusDot"></span>
        <span id="statusText">Disconnected</span>
        <button onclick="connect()">Connect</button>
        <button onclick="disconnect()">Disconnect</button>
    </div>
    
    <div class="controls">
        <div class="control-group">
            <label>Speed: <span id="speedVal">50</span>%</label>
            <input type="range" id="speed" min="10" max="100" value="50" oninput="document.getElementById('speedVal').textContent=this.value">
        </div>
        <div class="control-group">
            <label>Hold Time: <span id="holdVal">1.0</span>s</label>
            <input type="range" id="hold" min="0.1" max="5" step="0.1" value="1" oninput="document.getElementById('holdVal').textContent=this.value">
        </div>
        <button class="emergency" onclick="emergencyStop()">⛔ EMERGENCY STOP</button>
    </div>
    
    <div class="gestures" id="gestures"></div>
    
    <h2 style="margin-bottom: 0.5rem; font-size: 1rem;">Execution Log</h2>
    <div class="log" id="log"></div>
    
    <script>
        const gestures = ['open_hand', 'closed_fist', 'thumbs_up', 'thumbs_down', 'peace_sign', 'ok_sign', 'point', 'rock_n_roll', 'wave'];
        
        gestures.forEach(name => {
            const btn = document.createElement('button');
            btn.className = 'gesture-btn';
            btn.textContent = name.replace(/_/g, ' ');
            btn.onclick = () => executeGesture(name);
            document.getElementById('gestures').appendChild(btn);
        });
        
        function connect() {
            fetch('/api/connect', { method: 'POST' })
                .then(r => r.json())
                .then(d => { updateStatus(d); addLog(d.message || 'Connected'); })
                .catch(e => addLog('Error: ' + e));
        }
        
        function disconnect() {
            fetch('/api/disconnect', { method: 'POST' })
                .then(r => r.json())
                .then(d => { updateStatus(d); addLog('Disconnected'); })
                .catch(e => addLog('Error: ' + e));
        }
        
        function executeGesture(name) {
            const speed = document.getElementById('speed').value;
            const hold = document.getElementById('hold').value;
            fetch('/api/gesture', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ gesture: name, speed: parseInt(speed), hold_time: parseFloat(hold) })
            })
            .then(r => r.json())
            .then(d => { addLog(d.message || 'Executed ' + name); })
            .catch(e => addLog('Error: ' + e));
        }
        
        function emergencyStop() {
            fetch('/api/emergency', { method: 'POST' })
                .then(r => r.json())
                .then(d => { addLog('EMERGENCY STOP'); updateStatus(d); })
                .catch(e => addLog('Error: ' + e));
        }
        
        function updateStatus(data) {
            const dot = document.getElementById('statusDot');
            const text = document.getElementById('statusText');
            if (data.connected) {
                dot.className = 'status-dot connected';
                text.textContent = 'Connected';
            } else {
                dot.className = 'status-dot';
                text.textContent = 'Disconnected';
            }
        }
        
        function addLog(msg) {
            const log = document.getElementById('log');
            const line = document.createElement('div');
            line.className = 'log-line';
            line.textContent = new Date().toLocaleTimeString() + ' - ' + msg;
            log.appendChild(line);
            log.scrollTop = log.scrollHeight;
        }
        
        setInterval(() => {
            fetch('/api/status').then(r => r.json()).then(updateStatus).catch(() => {});
        }, 2000);
    </script>
</body>
</html>
"""


@app.route("/")
def index():
    """Serve main control interface."""
    return render_template_string(HTML_TEMPLATE)


@app.route("/api/status")
def api_status():
    """Get connection status."""
    try:
        ctrl = get_controller()
        status = ctrl.get_status()
        return jsonify({
            "connected": status.get("connected", False),
            "initialized": status.get("initialized", False),
        })
    except Exception as e:
        return jsonify({"connected": False, "error": str(e)})


@app.route("/api/connect", methods=["POST"])
def api_connect():
    """Connect to hardware."""
    try:
        ctrl = get_controller()
        if ctrl.initialize():
            return jsonify({"success": True, "connected": True, "message": "Connected"})
        return jsonify({"success": False, "connected": False, "message": "Connection failed"})
    except Exception as e:
        return jsonify({"success": False, "connected": False, "message": str(e)})


@app.route("/api/disconnect", methods=["POST"])
def api_disconnect():
    """Disconnect from hardware."""
    try:
        ctrl = get_controller()
        ctrl.shutdown()
        return jsonify({"success": True, "connected": False, "message": "Disconnected"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route("/api/gesture", methods=["POST"])
def api_gesture():
    """Execute a gesture."""
    try:
        data = request.get_json() or {}
        gesture = data.get("gesture", "open_hand")
        speed = data.get("speed")
        hold_time = data.get("hold_time")
        
        ctrl = get_controller()
        if not ctrl._initialized:
            return jsonify({"success": False, "message": "Not connected"})
        
        if gesture == "wave":
            success = ctrl.execute_wave(hold_time=hold_time or 1.0)
        else:
            success = ctrl.execute_gesture(gesture, speed=speed, hold_time=hold_time)
        
        return jsonify({"success": success, "message": f"Executed {gesture}"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route("/api/emergency", methods=["POST"])
def api_emergency():
    """Trigger emergency stop."""
    try:
        ctrl = get_controller()
        ctrl.emergency_stop()
        return jsonify({"success": True, "connected": ctrl._driver.is_connected})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)})


@app.route("/api/log")
def api_log():
    """Get execution log."""
    return jsonify({"log": _execution_log})


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("Starting web interface at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
