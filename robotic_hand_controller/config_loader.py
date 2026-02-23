"""
Configuration loader for robotic hand controller.

Reads config.json and provides ConfigManager for runtime access.
"""

import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional


class ConfigManager:
    """
    Runtime configuration manager for robotic hand controller.
    
    Loads from config.json and provides typed access to settings.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        self._config_path = config_path or str(Path(__file__).parent.parent / "config.json")
        self._config: Dict[str, Any] = {}
        self._logger = logging.getLogger(__name__)
        self.load()
    
    def load(self) -> bool:
        """
        Load configuration from JSON file.
        
        Returns:
            True if loaded successfully
        """
        try:
            with open(self._config_path, "r") as f:
                self._config = json.load(f)
            self._logger.info(f"Loaded config from {self._config_path}")
            return True
        except FileNotFoundError:
            self._logger.warning(f"Config file not found: {self._config_path}")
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
            "calibration": {},
            "safety": {
                "max_position": 180,
                "min_position": 0,
                "emergency_stop_enabled": True,
            },
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get config value by dot-notation key (e.g., 'hardware.serial_port')."""
        keys = key.split(".")
        value = self._config
        for k in keys:
            value = value.get(k) if isinstance(value, dict) else default
            if value is None:
                return default
        return value
    
    @property
    def hardware_type(self) -> str:
        """Hardware driver type: unitree, tesla, or generic."""
        return self.get("hardware.type", "generic")
    
    @property
    def serial_port(self) -> str:
        """Serial port path."""
        return self.get("hardware.serial_port", "/dev/ttyUSB0")
    
    @property
    def baudrate(self) -> int:
        """Serial baud rate."""
        return self.get("hardware.baudrate", 115200)
    
    @property
    def serial_timeout(self) -> float:
        """Serial timeout in seconds."""
        return self.get("hardware.timeout", 0.5)
    
    @property
    def default_speed(self) -> int:
        """Default gesture execution speed (0-100)."""
        return self.get("gestures.default_speed", 50)
    
    @property
    def hold_time(self) -> float:
        """Time to hold each gesture pose in seconds."""
        return self.get("gestures.hold_time", 1.0)
    
    @property
    def interpolation_steps(self) -> int:
        """Number of steps for smooth gesture interpolation."""
        return self.get("gestures.interpolation_steps", 10)
    
    @property
    def calibration(self) -> Dict[str, float]:
        """Joint calibration offsets."""
        return self.get("calibration", {})
    
    @property
    def safety_limits(self) -> Dict[str, Any]:
        """Safety configuration."""
        return self.get("safety", {})
    
    def get_calibration_offset(self, joint_name: str) -> float:
        """Get calibration offset for a joint."""
        return self.calibration.get(joint_name, 0.0)
