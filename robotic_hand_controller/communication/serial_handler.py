"""
Serial communication handler for robotic hand control.
Cross-platform USB serial with automatic port detection, queuing, and checksum verification.
"""

import json
import logging
import platform
import struct
import threading
import time
from collections import deque
from typing import Optional, List, Union, Any
import serial
import serial.tools.list_ports


def _calculate_checksum(data: bytes) -> int:
    """Simple XOR checksum for verification."""
    checksum = 0
    for b in data:
        checksum ^= b
    return checksum & 0xFF


class SerialCommunication:
    """
    Reliable USB serial communication for robotic hand control.
    Supports both ASCII (JSON) and binary protocols.
    Cross-platform: Windows, macOS, Linux.
    """

    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        timeout: float = 0.5,
        write_timeout: float = 0.5,
        logger: Optional[logging.Logger] = None,
    ):
        self._port = port
        self._baudrate = baudrate
        self._timeout = timeout
        self._write_timeout = write_timeout
        self._logger = logger or logging.getLogger(self.__class__.__name__)
        self._serial: Optional[serial.Serial] = None
        self._message_queue: deque = deque()
        self._lock = threading.Lock()
        self._connected = False

    @property
    def is_connected(self) -> bool:
        return self._connected and self._serial is not None and self._serial.is_open

    @staticmethod
    def list_ports() -> List[dict]:
        """
        Enumerate available serial ports.
        Returns list of dicts with 'device', 'description', 'hwid'.
        """
        ports = []
        for p in serial.tools.list_ports.comports():
            ports.append({
                "device": p.device,
                "description": p.description or "Unknown",
                "hwid": p.hwid or "",
            })
        return ports

    @staticmethod
    def auto_detect_port() -> Optional[str]:
        """
        Try to auto-detect a likely robotic hand port.
        Prefers /dev/ttyUSB*, /dev/ttyACM* on Linux; COM* on Windows.
        """
        system = platform.system()
        ports = SerialCommunication.list_ports()

        # Prefer common patterns
        preferred = []
        if system == "Linux":
            preferred = ["ttyUSB", "ttyACM", "ttyS"]
        elif system == "Darwin":
            preferred = ["usbserial", "usbmodem", "tty.usb"]
        elif system == "Windows":
            preferred = ["COM"]

        for prefix in preferred:
            for p in ports:
                dev = p["device"]
                if any(dev.upper().find(prefix.upper()) >= 0 for prefix in preferred):
                    return dev

        # Fallback: first available port
        if ports:
            return ports[0]["device"]
        return None

    def connect(
        self,
        port: Optional[str] = None,
        baudrate: Optional[int] = None,
        **kwargs,
    ) -> bool:
        """
        Open serial connection.
        Uses auto-detection if port is None.
        """
        port = port or self._port
        baudrate = baudrate or self._baudrate

        if not port:
            port = self.auto_detect_port()
            if not port:
                self._logger.error("No serial port specified and auto-detection found none")
                return False

        try:
            with self._lock:
                if self._serial and self._serial.is_open:
                    self._serial.close()

                self._serial = serial.Serial(
                    port=port,
                    baudrate=baudrate,
                    timeout=self._timeout,
                    write_timeout=self._write_timeout,
                    **kwargs,
                )
                self._port = port
                self._baudrate = baudrate
                self._connected = True
                self._logger.info(f"Connected to {port} at {baudrate} baud")
                return True
        except serial.SerialException as e:
            self._logger.error(f"Failed to connect to {port}: {e}")
            self._connected = False
            return False

    def disconnect(self) -> bool:
        """Close serial connection."""
        try:
            with self._lock:
                if self._serial and self._serial.is_open:
                    self._serial.close()
                self._serial = None
                self._connected = False
                self._logger.info("Disconnected")
                return True
        except Exception as e:
            self._logger.error(f"Disconnect error: {e}")
            return False

    def write_ascii(self, message: Union[str, dict]) -> bool:
        """
        Send ASCII message. If dict, serializes to JSON.
        Adds newline terminator.
        """
        if isinstance(message, dict):
            message = json.dumps(message)
        if not message.endswith("\n"):
            message += "\n"
        return self._write_raw(message.encode("utf-8"))

    def write_binary(self, data: bytes, with_checksum: bool = True) -> bool:
        """Send binary data, optionally with checksum byte appended."""
        if with_checksum:
            data = data + bytes([_calculate_checksum(data)])
        return self._write_raw(data)

    def _write_raw(self, data: bytes) -> bool:
        """Low-level write."""
        if not self.is_connected or not self._serial:
            self._logger.error("Not connected")
            return False
        try:
            with self._lock:
                self._serial.write(data)
                self._serial.flush()
            return True
        except serial.SerialException as e:
            self._logger.error(f"Write failed: {e}")
            self._connected = False
            return False

    def read_ascii(self, timeout: Optional[float] = None) -> Optional[str]:
        """Read line of ASCII. Returns None on timeout/error."""
        if not self.is_connected or not self._serial:
            return None
        old_timeout = self._serial.timeout
        if timeout is not None:
            self._serial.timeout = timeout
        try:
            line = self._serial.readline().decode("utf-8", errors="ignore").strip()
            return line if line else None
        except Exception as e:
            self._logger.error(f"Read failed: {e}")
            return None
        finally:
            self._serial.timeout = old_timeout

    def read_json(self, timeout: Optional[float] = None) -> Optional[dict]:
        """Read and parse JSON line."""
        line = self.read_ascii(timeout=timeout)
        if not line:
            return None
        try:
            return json.loads(line)
        except json.JSONDecodeError:
            return None

    def read_binary(self, length: int, verify_checksum: bool = True) -> Optional[bytes]:
        """Read binary data. If verify_checksum, last byte is checksum."""
        if not self.is_connected or not self._serial:
            return None
        to_read = length + (1 if verify_checksum else 0)
        try:
            data = self._serial.read(to_read)
            if len(data) < to_read:
                return None
            if verify_checksum:
                payload = data[:length]
                expected = _calculate_checksum(payload)
                actual = data[length]
                if expected != actual:
                    self._logger.warning("Checksum mismatch")
                    return None
                return payload
            return data[:length]
        except Exception as e:
            self._logger.error(f"Binary read failed: {e}")
            return None

    def send_command(self, cmd: dict, expect_response: bool = False) -> Optional[Any]:
        """
        Send JSON command and optionally wait for response.
        Returns response dict or None.
        """
        if not self.write_ascii(cmd):
            return None
        if expect_response:
            return self.read_json(timeout=self._timeout * 2)
        return None

    def __enter__(self) -> "SerialCommunication":
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.disconnect()
