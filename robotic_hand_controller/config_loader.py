"""
Configuration loader for robotic hand controller.
Reads config.json and provides ConfigManager for runtime access.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigManager:
    """Runtime configuration manager for robotic hand controller."""

    def __init__(self, config_path: Optional[str] = None):
        self._logger = logging.getLogger(self.__class__.__name__)
        self._config_path = config_path or str(Path(__file__).parent.parent / "config.json")
        self._config: Dict[str, Any] = {}
        self.load()

    def load(self, path: Optional[str] = None) -> bool:
        """Load configuration from JSON file."""
        path = path or self._config_path
        try:
            with open(path, "r") as f:
                self._config = json.load(f)
            self._config_path = path
            self._logger.info(f"Loaded config from {path}")
            return True
        except FileNotFoundError:
            self._logger.warning(f"Config file not found: {path}")
            self._config = self._default_config()
            return False
        except json.JSONDecodeError as e:
            self._logger.error(f"Invalid config JSON: {e}")
            self._config = self._default_config()
            return False

    def _default_config(self) -> Dict[str, Any]:
        """Return default configuration."""
        return {
            "hardware": {
                "type": "generic",
                "serial_port": "/dev/ttyUSB0",
                "baudrate": 115200,
                "timeout": 0.5,
            },
            "gestures": {
                "default_speed": 50,
                "hold_time": 1.0,
                "interpolation_steps": 10,
            },
            "joint_calibration": {},
            "safety": {
                "max_position": 90,
                "min_position": 0,
                "emergency_stop_enabled": True,
            },
        }

    @property
    def hardware_type(self) -> str:
        return self._config.get("hardware", {}).get("type", "generic")

    @property
    def serial_port(self) -> str:
        return self._config.get("hardware", {}).get("serial_port", "/dev/ttyUSB0")

    @property
    def baudrate(self) -> int:
        return self._config.get("hardware", {}).get("baudrate", 115200)

    @property
    def timeout(self) -> float:
        return self._config.get("hardware", {}).get("timeout", 0.5)

    @property
    def default_speed(self) -> int:
        return self._config.get("gestures", {}).get("default_speed", 50)

    @property
    def hold_time(self) -> float:
        return self._config.get("gestures", {}).get("hold_time", 1.0)

    @property
    def interpolation_steps(self) -> int:
        return self._config.get("gestures", {}).get("interpolation_steps", 10)

    @property
    def joint_calibration(self) -> Dict[str, float]:
        return self._config.get("joint_calibration", {})

    @property
    def safety_limits(self) -> Dict[str, Any]:
        return self._config.get("safety", {})

    def get(self, key: str, default: Any = None) -> Any:
        """Get nested config value by dot-separated key (e.g. 'hardware.baudrate')."""
        keys = key.split(".")
        val = self._config
        for k in keys:
            val = val.get(k) if isinstance(val, dict) else None
            if val is None:
                return default
        return val
