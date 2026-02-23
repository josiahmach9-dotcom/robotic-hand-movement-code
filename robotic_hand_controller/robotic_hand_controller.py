"""
Main Robotic Hand Controller - Orchestrates driver, gestures, and execution.
"""

import logging
import time
from typing import Dict, List, Optional, Union

from .drivers.base_driver import RoboticHandDriver, JointName
from .gestures import HandGestures, interpolate
from .config_loader import ConfigManager


def _create_driver(config: ConfigManager) -> RoboticHandDriver:
    """Factory to create appropriate driver from config."""
    from .drivers.unitree_driver import UnitreeHandDriver
    from .drivers.generic_servo_driver import GenericServoDriver
    from .drivers.tesla_driver import TeslaOptimusDriver

    hw_type = config.hardware_type
    port = config.serial_port
    baudrate = config.baudrate

    if hw_type == "unitree":
        return UnitreeHandDriver(port=port, baudrate=baudrate)
    elif hw_type == "tesla":
        return TeslaOptimusDriver(port=port, baudrate=baudrate)
    else:
        return GenericServoDriver(port=port, baudrate=baudrate)


class RoboticHandController:
    """
    Main controller for robotic hand operations.
    Manages connection lifecycle, gesture execution, timing, and error recovery.
    """

    def __init__(
        self,
        driver: Optional[RoboticHandDriver] = None,
        config: Optional[ConfigManager] = None,
    ):
        self._config = config or ConfigManager()
        self._driver = driver or _create_driver(self._config)
        self._logger = logging.getLogger(self.__class__.__name__)
        self._initialized = False

    def initialize(self, port: Optional[str] = None, **kwargs) -> bool:
        """
        Initialize and connect to the robotic hand.
        
        Args:
            port: Override serial port from config
            **kwargs: Additional driver-specific connection params
            
        Returns:
            True if initialization successful
        """
        if self._initialized:
            self._logger.warning("Already initialized")
            return True

        target_port = port or self._config.serial_port
        if not self._driver.connect(port=target_port, baudrate=self._config.baudrate, **kwargs):
            # Try fallback ports
            for fallback in self._config.fallback_ports:
                self._logger.info(f"Trying fallback port: {fallback}")
                if self._driver.connect(port=fallback, baudrate=self._config.baudrate, **kwargs):
                    break
            else:
                if not self._driver.is_connected:
                    self._logger.error("Failed to connect to any port")
                    return False

        self._initialized = True
        self._logger.info("Controller initialized successfully")
        return True

    def shutdown(self) -> bool:
        """Safely shutdown and disconnect from hand."""
        if not self._initialized:
            return True

        try:
            self._driver.disconnect()
            self._initialized = False
            self._logger.info("Controller shutdown complete")
            return True
        except Exception as e:
            self._logger.error(f"Shutdown error: {e}")
            if self._config.safety_limits.get("emergency_stop_on_error", True):
                self._driver.emergency_stop()
            return False

    def execute_gesture(
        self,
        gesture: Union[str, Dict[JointName, float], List[Dict[JointName, float]]],
        speed: Optional[float] = None,
        hold_time: Optional[float] = None,
        interpolate_motion: bool = True,
    ) -> bool:
        """
        Execute a gesture.
        
        Args:
            gesture: Gesture name (str), single frame dict, or list of frames
            speed: Motion speed 0-1 (overrides config)
            hold_time: Seconds to hold final position (overrides config)
            interpolate_motion: Whether to interpolate between frames
            
        Returns:
            True if execution successful
        """
        if not self._driver.is_connected:
            self._logger.error("Not connected")
            return False

        # Resolve gesture to frames
        if isinstance(gesture, str):
            gesture_data = HandGestures.get_gesture(gesture)
            if gesture_data is None:
                self._logger.error(f"Unknown gesture: {gesture}")
                return False
        else:
            gesture_data = gesture

        frames: List[Dict[JointName, float]] = []
        if isinstance(gesture_data, dict):
            frames = [gesture_data]
        elif isinstance(gesture_data, list):
            frames = gesture_data
        else:
            self._logger.error("Invalid gesture format")
            return False

        # Apply calibration
        cal = self._config.calibration
        for frame in frames:
            for joint in list(frame.keys()):
                offset = cal.get(f"{joint.value}_offset", 0)
                frame[joint] = frame[joint] + offset

        # Interpolate if multiple frames and requested
        if interpolate_motion and len(frames) > 1:
            steps = self._config.interpolation_steps
            all_frames = []
            for i in range(len(frames) - 1):
                interp = interpolate(frames[i], frames[i + 1], steps)
                all_frames.extend(interp[:-1])  # Avoid duplicate
            all_frames.append(frames[-1])
            frames = all_frames

        # Apply speed (delay between frames)
        spd = speed if speed is not None else self._config.default_speed / 100.0
        delay = max(0.01, (1 - spd) * 0.1)  # Faster speed = less delay

        # Execute frames
        try:
            for frame in frames:
                if not self._driver.set_multiple_positions(frame):
                    self._logger.warning("Failed to set positions")
                time.sleep(delay)

            # Hold final position
            ht = hold_time if hold_time is not None else self._config.hold_time
            time.sleep(ht)
            return True
        except Exception as e:
            self._logger.error(f"Gesture execution failed: {e}")
            if self._config.safety_limits.get("emergency_stop_on_error", True):
                self._driver.emergency_stop()
            return False

    def execute_sequence(
        self,
        gestures: List[Union[str, Dict[JointName, float]]],
        speed: Optional[float] = None,
        hold_time: Optional[float] = None,
        pause_between: float = 0.5,
    ) -> bool:
        """
        Execute a sequence of gestures.
        
        Args:
            gestures: List of gesture names or position dicts
            speed: Motion speed
            hold_time: Hold time per gesture
            pause_between: Pause between gestures (seconds)
            
        Returns:
            True if all gestures executed successfully
        """
        for i, gesture in enumerate(gestures):
            if not self.execute_gesture(gesture, speed=speed, hold_time=hold_time):
                self._logger.error(f"Sequence failed at gesture {i}: {gesture}")
                return False
            if i < len(gestures) - 1:
                time.sleep(pause_between)
        return True

    def emergency_stop(self) -> bool:
        """Immediately stop all motion."""
        return self._driver.emergency_stop()

    def get_status(self) -> Dict:
        """Get controller and hardware status."""
        status = {
            "initialized": self._initialized,
            "connected": self._driver.is_connected if self._driver else False,
        }
        if self._driver:
            status.update(self._driver.get_status())
            positions = self._driver.get_all_positions()
            if positions:
                status["positions"] = {j.value: p for j, p in positions.items()}
        return status

    def __enter__(self):
        self.initialize()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.shutdown()
        return False


def main():
    """Command-line entry point."""
    logging.basicConfig(level=logging.INFO)
    with RoboticHandController() as controller:
        # 1. Status
        print("Status:", controller.get_status())

        # 2. Execute individual gestures
        controller.execute_gesture("open_hand")
        controller.execute_gesture("thumbs_up")
        controller.execute_gesture("peace_sign")

        # 3. Run gesture sequence
        controller.execute_sequence(
            ["open_hand", "closed_fist", "thumbs_up", "wave"],
            hold_time=0.5,
            pause_between=0.3,
        )

        # 4. Display status
        print("Final status:", controller.get_status())

        # 5. Safely disconnected via context manager


if __name__ == "__main__":
    main()
