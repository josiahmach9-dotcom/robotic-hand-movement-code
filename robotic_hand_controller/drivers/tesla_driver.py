"""
Tesla Optimus hand driver.
Connects to Tesla Optimus hand interface.
Uses proprietary protocol when available, falls back to generic servo protocol.
"""

import json
import logging
from typing import Dict, Optional, Any

from robotic_hand_controller.drivers.base_driver import (
    RoboticHandDriver,
    JointName,
    HandStatus,
)
from robotic_hand_controller.drivers.generic_servo_driver import GenericServoDriver
from robotic_hand_controller.communication.serial_handler import SerialCommunication


class TeslaOptimusDriver(RoboticHandDriver):
    """
    Driver for Tesla Optimus robotic hand.
    16 actuators, smooth motion control, telemetry feedback.
    Uses Tesla API when available, otherwise generic servo fallback.
    """

    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        api_key: Optional[str] = None,
        use_fallback: bool = True,
        logger: Optional[logging.Logger] = None,
    ):
        super().__init__(logger=logger)
        self._port = port
        self._baudrate = baudrate
        self._api_key = api_key
        self._use_fallback = use_fallback
        self._serial = SerialCommunication(
            port=port,
            baudrate=baudrate,
            logger=logger,
        )
        self._fallback_driver: Optional[GenericServoDriver] = None
        self._tesla_mode = False  # True if using Tesla protocol

    def connect(self, port: Optional[str] = None, baudrate: Optional[int] = None, **kwargs) -> bool:
        """Connect to Tesla Optimus hand. Tries Tesla protocol first, then fallback."""
        self._set_status(HandStatus.CONNECTING)
        port = port or self._port
        baudrate = baudrate or self._baudrate

        if self._serial.connect(port=port, baudrate=baudrate, **kwargs):
            # Try Tesla handshake
            if self._try_tesla_protocol():
                self._tesla_mode = True
                self._set_status(HandStatus.CONNECTED)
                self._logger.info("Connected via Tesla Optimus protocol")
                return True

            # Fallback to generic servo
            if self._use_fallback:
                self._fallback_driver = GenericServoDriver(
                    port=port,
                    baudrate=baudrate,
                    logger=self._logger,
                )
                if self._fallback_driver.connect(port=port, baudrate=baudrate):
                    self._tesla_mode = False
                    self._set_status(HandStatus.CONNECTED)
                    self._logger.info("Using generic servo fallback")
                    return True

            self._serial.disconnect()
            self._set_status(HandStatus.ERROR, "Could not establish Tesla or fallback connection")
            return False

        self._set_status(HandStatus.ERROR, "Serial connection failed")
        return False

    def _try_tesla_protocol(self) -> bool:
        """Attempt Tesla handshake. Returns True if Tesla hand responds."""
        try:
            # Tesla handshake: send identity request
            cmd = {"type": "handshake", "client": "robotic_hand_controller"}
            if self._api_key:
                cmd["api_key"] = self._api_key
            resp = self._serial.send_command(cmd, expect_response=True)
            if resp and resp.get("type") == "handshake_ack":
                return True
        except Exception as e:
            self._logger.debug(f"Tesla protocol handshake failed: {e}")
        return False

    def disconnect(self) -> bool:
        """Disconnect from hand."""
        if self._fallback_driver:
            self._fallback_driver.disconnect()
            self._fallback_driver = None
        self._serial.disconnect()
        self._tesla_mode = False
        self._set_status(HandStatus.DISCONNECTED)
        return True

    def set_joint_position(self, joint: JointName, position: float) -> bool:
        """Set joint with smooth motion in Tesla mode."""
        if self._tesla_mode:
            return self._tesla_set_joint(joint, position)
        if self._fallback_driver:
            return self._fallback_driver.set_joint_position(joint, position)
        return False

    def _tesla_set_joint(self, joint: JointName, position: float) -> bool:
        """Send position via Tesla protocol (smooth motion)."""
        cmd = {
            "type": "set_joint",
            "joint": joint.value,
            "position": position,
            "smooth": True,
        }
        resp = self._serial.send_command(cmd, expect_response=True)
        return resp is not None and resp.get("ok", False)

    def set_positions(self, positions: Dict[JointName, float]) -> bool:
        """Batch set with smooth interpolation in Tesla mode."""
        if self._tesla_mode:
            cmd = {
                "type": "set_positions",
                "positions": {j.value: p for j, p in positions.items()},
                "smooth": True,
            }
            resp = self._serial.send_command(cmd, expect_response=True)
            return resp is not None and resp.get("ok", False)
        if self._fallback_driver:
            return self._fallback_driver.set_positions(positions)
        return False

    def get_all_positions(self) -> Optional[Dict[JointName, float]]:
        """Get telemetry feedback from Tesla hand."""
        if self._tesla_mode:
            cmd = {"type": "get_telemetry"}
            resp = self._serial.send_command(cmd, expect_response=True)
            if resp and "positions" in resp:
                result = {}
                for k, v in resp["positions"].items():
                    try:
                        result[JointName(k)] = float(v)
                    except (ValueError, KeyError):
                        pass
                return result if result else None
        if self._fallback_driver:
            return self._fallback_driver.get_all_positions()
        return None

    def emergency_stop(self) -> bool:
        """Emergency stop."""
        if self._tesla_mode:
            resp = self._serial.send_command({"type": "emergency_stop"}, expect_response=True)
            if resp and resp.get("ok"):
                self._set_status(HandStatus.EMERGENCY_STOP)
                return True
        if self._fallback_driver:
            return self._fallback_driver.emergency_stop()
        return False
