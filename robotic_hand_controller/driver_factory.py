"""
Driver factory - Create appropriate driver based on config.
"""

from typing import Optional

from .config_loader import ConfigManager
from .drivers import GenericServoDriver, UnitreeHandDriver, TeslaOptimusDriver
from .drivers.base_driver import RoboticHandDriver


def create_driver(config: Optional[ConfigManager] = None) -> RoboticHandDriver:
    """
    Create driver instance based on config hardware type.
    
    Args:
        config: ConfigManager (uses default if None)
        
    Returns:
        Configured RoboticHandDriver instance
    """
    config = config or ConfigManager()
    hw_type = config.hardware_type.lower()
    
    if hw_type == "unitree":
        return UnitreeHandDriver(
            port=config.serial_port,
            baudrate=config.baudrate,
            timeout=config.serial_timeout,
        )
    elif hw_type == "tesla":
        return TeslaOptimusDriver(
            port=config.serial_port,
            use_fallback=True,
        )
    else:
        return GenericServoDriver(
            port=config.serial_port,
            baudrate=config.baudrate,
        )
