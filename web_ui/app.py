"""
Web-based control interface for robotic hand.
Flask server on localhost:5000 with real-time gesture control.
"""

import json
import logging
import threading
from pathlib import Path

from flask import Flask, render_template, request, jsonify

# Add parent to path
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from robotic_hand_controller import RoboticHandController

app = Flask(__name__)
app.config["SECRET_KEY"] = "robotic-hand-secret"

# Global controller instance
_controller: RoboticHandController = None
_controller_lock = threading.Lock()

logging.basicConfig(level=logging.INFO)


def get_controller() -> RoboticHandController:
    """Get or create controller instance."""
    global _controller
    with _controller_lock:
        if _controller is None:
            _controller = RoboticHandController()
        return _controller


@app.route("/")
def index():
    """Serve main UI."""
    return render_template("index.html")


@app.route("/api/status")
def api_status():
    """Get connection and hand status."""
    try:
        ctrl = get_controller()
        return jsonify(ctrl.get_status())
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/connect", methods=["POST"])
def api_connect():
    """Connect to robotic hand."""
    try:
        ctrl = get_controller()
        data = request.get_json() or {}
        port = data.get("port")
        if ctrl.initialize(port=port):
            return jsonify({"success": True, "status": ctrl.get_status()})
        return jsonify({"success": False, "error": "Connection failed"}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/disconnect", methods=["POST"])
def api_disconnect():
    """Disconnect from hand."""
    try:
        ctrl = get_controller()
        ctrl.shutdown()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/gesture", methods=["POST"])
def api_gesture():
    """Execute a gesture."""
    try:
        ctrl = get_controller()
        data = request.get_json() or {}
        gesture = data.get("gesture")
        speed = data.get("speed")
        hold_time = data.get("hold_time")

        if not gesture:
            return jsonify({"success": False, "error": "No gesture specified"}), 400

        if ctrl.execute_gesture(gesture, speed=speed, hold_time=hold_time):
            return jsonify({"success": True})
        return jsonify({"success": False, "error": "Execution failed"}), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/emergency_stop", methods=["POST"])
def api_emergency_stop():
    """Emergency stop all motion."""
    try:
        ctrl = get_controller()
        ctrl.emergency_stop()
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/ports")
def api_ports():
    """List available serial ports."""
    try:
        from robotic_hand_controller.communication.serial_handler import SerialCommunication
        ports = SerialCommunication.list_available_ports()
        return jsonify({"ports": ports})
    except Exception as e:
        return jsonify({"error": str(e), "ports": []}), 500


def main():
    print("Starting Robotic Hand Web UI at http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)


if __name__ == "__main__":
    main()
