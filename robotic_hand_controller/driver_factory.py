"""
Factory to create the appropriate driver from config.
"""

from typing import Optional

from robotic_hand_controller.config_loader import ConfigManager
from robotic_hand_controller.drivers.base_driver import RoboticHandDriver
from robotic_hand_controller.drivers.unitree_driver import UnitreeHandDriver
from robotic_hand_controller.drivers.generic_servo_driver import GenericServoDriver
from robotic_hand_controller.drivers.tesla_driver import TeslaOptimusDriver


def create_driver(config: Optional[ConfigManager] = None) -> RoboticHandDriver:
    """
    Create driver based on config hardware type.
    Returns UnitreeHandDriver, GenericServoDriver, or TeslaOptimusDriver.
    """
    config = config or ConfigManager()
    hw_type = config.hardware_type.lower()

    if hw_type == "unitree":
        return UnitreeHandDriver(
            port=config.serial_port,
            baudrate=config.baudrate,
            timeout=config.timeout,
        )
    if hw_type == "tesla":
        return TeslaOptimusDriver(
            port=config.serial_port,
            baudrate=config.baudrate,
        )
    # Default: generic
    return GenericServoDriver(
        port=config.serial_port,
        baudrate=config.baudrate,
        speed_percent=config.default_speed,
    )
