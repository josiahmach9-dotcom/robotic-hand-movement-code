"""
Configuration loader for robotic hand controller.
Reads config.json and provides ConfigManager for runtime access.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


def _find_config_path() -> Optional[Path]:
    """Find config.json in project root or current directory."""
    candidates = [
        Path(__file__).parent.parent / "config.json",
        Path.cwd() / "config.json",
        Path(os.environ.get("ROBOTIC_HAND_CONFIG", "")),
    ]
    for p in candidates:
        if p and p.exists():
            return p
    return None


class ConfigManager:
    """
    Runtime configuration manager for robotic hand controller.
    Loads from config.json and provides typed access to settings.
    """

    def __init__(self, config_path: Optional[str] = None):
        self._config: Dict[str, Any] = {}
        path = Path(config_path) if config_path else _find_config_path()
        if path and path.exists():
            with open(path) as f:
                self._config = json.load(f)
        else:
            self._config = self._default_config()

    def _default_config(self) -> Dict[str, Any]:
        """Return default configuration."""
        return {
            "hardware": {
                "type": "generic",
                "serial_port": "/dev/ttyUSB0",
                "baudrate": 115200,
            },
            "gestures": {
                "default_speed": 50,
                "hold_time": 1.0,
                "interpolation_steps": 10,
            },
            "calibration": {},
            "safety": {
                "max_position": 90,
                "min_position": -30,
                "emergency_stop_on_error": True,
                "connection_timeout_sec": 5,
            },
        }

    @property
    def hardware_type(self) -> str:
        """Get hardware type: unitree, tesla, or generic."""
        return self._config.get("hardware", {}).get("type", "generic").lower()

    @property
    def serial_port(self) -> str:
        """Get serial port path."""
        return self._config.get("hardware", {}).get("serial_port", "/dev/ttyUSB0")

    @property
    def baudrate(self) -> int:
        """Get baud rate."""
        return self._config.get("hardware", {}).get("baudrate", 115200)

    @property
    def fallback_ports(self) -> list:
        """Get fallback port list."""
        return self._config.get("hardware", {}).get("fallback_ports", [])

    @property
    def default_speed(self) -> int:
        """Get default gesture speed (10-100)."""
        return self._config.get("gestures", {}).get("default_speed", 50)

    @property
    def hold_time(self) -> float:
        """Get default hold time in seconds."""
        return self._config.get("gestures", {}).get("hold_time", 1.0)

    @property
    def interpolation_steps(self) -> int:
        """Get interpolation steps for smooth motion."""
        return self._config.get("gestures", {}).get("interpolation_steps", 10)

    @property
    def calibration(self) -> Dict[str, float]:
        """Get calibration offsets."""
        return self._config.get("calibration", {})

    @property
    def safety_limits(self) -> Dict[str, Any]:
        """Get safety limits."""
        return self._config.get("safety", {})

    def get(self, key: str, default: Any = None) -> Any:
        """Get arbitrary config value by dot-notation key (e.g., 'hardware.type')."""
        parts = key.split(".")
        value = self._config
        for part in parts:
            value = value.get(part) if isinstance(value, dict) else default
            if value is None:
                return default
        return value
