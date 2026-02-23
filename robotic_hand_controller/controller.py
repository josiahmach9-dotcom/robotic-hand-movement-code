"""
Main Robotic Hand Controller - Orchestrates driver and gesture execution.

Manages connection lifecycle, timing, motion speed, status monitoring,
and error recovery with emergency stop support.
"""

import logging
import time
from typing import Any, Dict, List, Optional, Union

from .gestures import HandGestures
from .config_loader import ConfigManager


class RoboticHandController:
    """
    High-level controller for robotic hand operations.
    
    Takes a driver as initialization parameter and provides:
    - Connection lifecycle management
    - Gesture execution with timing and speed control
    - Status monitoring and logging
    - Error recovery and emergency stop
    """
    
    def __init__(
        self,
        driver: Any,
        config: Optional[ConfigManager] = None,
        logger: Optional[logging.Logger] = None,
    ):
        self._driver = driver
        self._config = config or ConfigManager()
        self._logger = logger or logging.getLogger(__name__)
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize controller and connect to hardware.
        
        Returns:
            True if initialization successful
        """
        if self._initialized:
            self._logger.warning("Controller already initialized")
            return True
        
        if not self._driver.connect():
            self._logger.error("Failed to connect to hardware")
            return False
        
        self._initialized = True
        self._logger.info("Controller initialized")
        return True
    
    def shutdown(self) -> None:
        """Safely disconnect and release resources."""
        if not self._initialized:
            return
        
        self._driver.disconnect()
        self._initialized = False
        self._logger.info("Controller shutdown complete")
    
    def execute_gesture(
        self,
        gesture: Union[str, Dict[str, float]],
        speed: Optional[int] = None,
        hold_time: Optional[float] = None,
    ) -> bool:
        """
        Execute a single gesture.
        
        Args:
            gesture: Gesture name (e.g., 'thumbs_up') or position dict
            speed: Override default speed (0-100)
            hold_time: Seconds to hold pose
            
        Returns:
            True if execution successful
        """
        if not self._initialized or not self._driver.is_connected:
            self._logger.error("Controller not initialized")
            return False
        
        # Resolve gesture to positions
        if isinstance(gesture, str):
            gestures = HandGestures.get_all_gestures()
            if gesture not in gestures:
                self._logger.error(f"Unknown gesture: {gesture}")
                return False
            positions = gestures[gesture]
        else:
            positions = gesture
        
        # Apply calibration
        positions = self._apply_calibration(positions)
        
        # Execute
        speed_val = speed if speed is not None else self._config.default_speed
        hold = hold_time if hold_time is not None else self._config.hold_time
        
        success = self._driver.set_positions(positions)
        if success:
            time.sleep(hold)
        return success
    
    def execute_sequence(
        self,
        gesture_names: List[str],
        speed: Optional[int] = None,
        hold_time: Optional[float] = None,
        pause_between: float = 0.5,
    ) -> bool:
        """
        Execute a sequence of gestures.
        
        Args:
            gesture_names: List of gesture names
            speed: Override default speed
            hold_time: Hold time per gesture
            pause_between: Pause between gestures
            
        Returns:
            True if all gestures executed successfully
        """
        all_success = True
        for i, name in enumerate(gesture_names):
            self._logger.info(f"Executing gesture {i+1}/{len(gesture_names)}: {name}")
            if not self.execute_gesture(name, speed=speed, hold_time=hold_time):
                all_success = False
                self._logger.warning(f"Gesture failed: {name}")
            if i < len(gesture_names) - 1:
                time.sleep(pause_between)
        return all_success
    
    def execute_wave(self, steps: int = 10, hold_time: float = 0.5) -> bool:
        """Execute wave gesture (multi-step sequence)."""
        if not self._initialized or not self._driver.is_connected:
            return False
        
        sequence = HandGestures.wave(steps=steps)
        for i, positions in enumerate(sequence):
            positions = self._apply_calibration(positions)
            if not self._driver.set_positions(positions):
                return False
            time.sleep(hold_time / len(sequence))
        return True
    
    def _apply_calibration(self, positions: Dict[str, float]) -> Dict[str, float]:
        """Add calibration offsets to positions."""
        result = {}
        for joint, pos in positions.items():
            offset = self._config.get_calibration_offset(joint)
            result[joint] = pos + offset
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """Get current controller and hardware status."""
        return {
            "initialized": self._initialized,
            "connected": self._driver.is_connected if self._initialized else False,
            "driver_status": self._driver.status.value if self._initialized else "unknown",
            "positions": self._driver.get_all_positions() if self._initialized else None,
        }
    
    def emergency_stop(self) -> None:
        """Immediately halt all motion."""
        self._driver.emergency_stop()
        self._logger.warning("Emergency stop triggered")
    
    def __enter__(self) -> "RoboticHandController":
        """Context manager entry."""
        self.initialize()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.shutdown()


def main():
    """Example: Connect, execute gestures, disconnect."""
    import sys
    from .drivers import GenericServoDriver
    
    logging.basicConfig(level=logging.INFO)
    
    # Create driver (use mock/simulated if no hardware)
    driver = GenericServoDriver(port="/dev/ttyUSB0")
    controller = RoboticHandController(driver)
    
    try:
        print("1. Connecting to hand...")
        if not controller.initialize():
            print("Connection failed. Run with hardware or check port.")
            sys.exit(1)
        
        print("2. Executing gestures...")
        controller.execute_gesture("open_hand")
        controller.execute_gesture("thumbs_up")
        controller.execute_gesture("peace_sign")
        
        print("3. Running sequence...")
        controller.execute_sequence(["closed_fist", "open_hand", "point"])
        
        print("4. Status:", controller.get_status())
        
    except KeyboardInterrupt:
        print("Interrupted")
    finally:
        print("5. Disconnecting...")
        controller.shutdown()
        print("Done.")
