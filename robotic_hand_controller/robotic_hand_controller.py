"""
Main robotic hand controller.
Orchestrates driver, gestures, and execution lifecycle.
"""

import logging
import time
from typing import Dict, List, Optional, Union

from robotic_hand_controller.drivers.base_driver import RoboticHandDriver, JointName, HandStatus
from robotic_hand_controller.gestures import HandGestures
from robotic_hand_controller.config_loader import ConfigManager


class RoboticHandController:
    """
    Main controller for robotic hand operations.
    Manages connection lifecycle, gesture execution, timing, and error recovery.
    """

    def __init__(
        self,
        driver: RoboticHandDriver,
        config: Optional[ConfigManager] = None,
        logger: Optional[logging.Logger] = None,
    ):
        self._driver = driver
        self._config = config or ConfigManager()
        self._logger = logger or logging.getLogger(self.__class__.__name__)
        self._initialized = False
        self._motion_speed = self._config.default_speed / 100.0  # 0-1 scale

    def initialize(self) -> bool:
        """Initialize and connect to the robotic hand."""
        if self._initialized:
            self._logger.warning("Already initialized")
            return True
        if self._driver.connect(
            port=self._config.serial_port,
            baudrate=self._config.baudrate,
        ):
            self._initialized = True
            self._logger.info("Controller initialized")
            return True
        self._logger.error("Failed to initialize")
        return False

    def shutdown(self) -> bool:
        """Safely shutdown and disconnect."""
        if not self._initialized:
            return True
        success = self._driver.disconnect()
        self._initialized = False
        self._logger.info("Controller shutdown")
        return success

    def execute_gesture(
        self,
        gesture: Union[str, Dict[JointName, float]],
        speed: Optional[float] = None,
        hold_time: Optional[float] = None,
        interpolate: bool = True,
    ) -> bool:
        """
        Execute a single gesture.
        gesture: gesture name (str) or position dict
        speed: 0-1 motion speed override
        hold_time: seconds to hold after reaching position
        interpolate: smooth interpolation to target
        """
        if not self._initialized or not self._driver.is_connected:
            self._logger.error("Not connected")
            return False

        positions = self._resolve_gesture(gesture)
        if positions is None:
            self._logger.error(f"Unknown gesture or invalid positions: {gesture}")
            return False

        speed = speed if speed is not None else self._motion_speed
        hold_time = hold_time if hold_time is not None else self._config.hold_time
        steps = self._config.interpolation_steps if interpolate else 1

        current = self._driver.get_all_positions() or {}
        start_pos = {j: current.get(j, 0.0) for j in positions}

        if steps > 1:
            sequence = HandGestures.interpolate(start_pos, positions, steps=steps)
        else:
            sequence = [positions]

        delay = 0.05 / max(0.01, speed)  # Base delay scaled by speed

        for i, pos in enumerate(sequence):
            if not self._driver.set_positions(pos):
                self._logger.warning(f"Failed at step {i + 1}/{len(sequence)}")
                return False
            time.sleep(delay)

        time.sleep(hold_time)
        return True

    def execute_sequence(
        self,
        gestures: List[Union[str, Dict[JointName, float]]],
        speed: Optional[float] = None,
        hold_time: Optional[float] = None,
        pause_between: float = 0.5,
    ) -> bool:
        """
        Execute a sequence of gestures.
        """
        for i, gesture in enumerate(gestures):
            if gesture == "wave":
                if not self._execute_wave(speed=speed, hold_time=hold_time):
                    return False
            else:
                if not self.execute_gesture(gesture, speed=speed, hold_time=hold_time):
                    self._logger.error(f"Sequence failed at gesture {i + 1}: {gesture}")
                    return False
            if i < len(gestures) - 1:
                time.sleep(pause_between)
        return True

    def _execute_wave(
        self,
        speed: Optional[float] = None,
        hold_time: Optional[float] = None,
    ) -> bool:
        """Execute wave gesture (multi-step sequence)."""
        sequence = HandGestures.wave()
        speed = speed or self._motion_speed
        hold_time = hold_time or self._config.hold_time
        steps = self._config.interpolation_steps
        delay = 0.05 / max(0.01, speed)

        for i, target in enumerate(sequence):
            current = self._driver.get_all_positions() or {}
            start = {j: current.get(j, 0.0) for j in target}
            interp = HandGestures.interpolate(start, target, steps=steps)
            for pos in interp:
                if not self._driver.set_positions(pos):
                    return False
                time.sleep(delay)
            time.sleep(hold_time / len(sequence))
        return True

    def _resolve_gesture(self, gesture: Union[str, Dict[JointName, float]]) -> Optional[Dict[JointName, float]]:
        """Resolve gesture name or dict to position dict."""
        if isinstance(gesture, dict):
            return gesture
        return HandGestures.get_gesture(gesture)

    def set_speed(self, speed: float) -> None:
        """Set motion speed 0-1 (or 0-100 if > 1, normalized)."""
        if speed > 1:
            speed = speed / 100.0
        self._motion_speed = max(0.01, min(1.0, speed))

    def emergency_stop(self) -> bool:
        """Immediately stop all motion."""
        return self._driver.emergency_stop()

    def get_status(self) -> HandStatus:
        """Get current hand status."""
        return self._driver.status

    def get_positions(self) -> Optional[Dict[JointName, float]]:
        """Get current joint positions."""
        return self._driver.get_all_positions()

    def __enter__(self) -> "RoboticHandController":
        self.initialize()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.shutdown()


def main_example():
    """Example: connect, execute gestures, disconnect."""
    import sys
    from robotic_hand_controller.drivers import GenericServoDriver
    from robotic_hand_controller.config_loader import ConfigManager

    logging.basicConfig(level=logging.INFO)

    config = ConfigManager()
    driver = GenericServoDriver(
        port=config.serial_port,
        baudrate=config.baudrate,
        speed_percent=config.default_speed,
    )
    controller = RoboticHandController(driver=driver, config=config)

    try:
        print("Initializing...")
        if not controller.initialize():
            print("Failed to connect. Check serial port and hardware.")
            sys.exit(1)

        print("Status:", controller.get_status())
        print("Executing open_hand...")
        controller.execute_gesture("open_hand")
        time.sleep(1)
        print("Executing thumbs_up...")
        controller.execute_gesture("thumbs_up")
        time.sleep(1)
        print("Executing sequence: peace_sign -> point -> rock_n_roll")
        controller.execute_sequence(["peace_sign", "point", "rock_n_roll"])
        print("Done.")
    except KeyboardInterrupt:
        print("Interrupted")
    finally:
        controller.shutdown()
        print("Disconnected.")


if __name__ == "__main__":
    main_example()
