"""
Serial communication handler for reliable USB serial communication.
Cross-platform support for Windows, macOS, and Linux.
"""

import json
import platform
import struct
import threading
import time
from collections import deque
from typing import Optional, List, Callable, Union
import logging

try:
    import serial
    import serial.tools.list_ports
    PYSERIAL_AVAILABLE = True
except ImportError:
    PYSERIAL_AVAILABLE = False
    serial = None

logger = logging.getLogger(__name__)


def _calculate_checksum(data: bytes) -> int:
    """Calculate simple XOR checksum for data verification."""
    checksum = 0
    for byte in data:
        checksum ^= byte
    return checksum


class SerialCommunication:
    """
    Reliable USB serial communication with:
    - Automatic port detection
    - Message queuing
    - Timeout handling
    - Checksum verification
    - ASCII and binary protocol support
    """

    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        timeout: float = 0.5,
        write_timeout: float = 0.5,
    ):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.write_timeout = write_timeout
        self._serial: Optional["serial.Serial"] = None
        self._message_queue: deque = deque()
        self._lock = threading.Lock()
        self._running = False

    @staticmethod
    def list_available_ports() -> List[dict]:
        """
        List all available serial ports.
        Works on Windows, macOS, and Linux.
        
        Returns:
            List of dicts with port info: port, description, manufacturer
        """
        if not PYSERIAL_AVAILABLE:
            logger.warning("pyserial not installed, cannot list ports")
            return []

        ports = []
        for port in serial.tools.list_ports.comports():
            ports.append({
                "port": port.device,
                "description": port.description or "Unknown",
                "manufacturer": port.manufacturer or "Unknown",
            })
        return ports

    @staticmethod
    def detect_port(patterns: Optional[List[str]] = None) -> Optional[str]:
        """
        Automatically detect serial port.
        
        Args:
            patterns: List of substrings to match in port description (e.g., ["USB", "ttyUSB"])
            
        Returns:
            First matching port path or None
        """
        ports = SerialCommunication.list_available_ports()
        if not ports:
            return None

        if patterns:
            for pattern in patterns:
                for port_info in ports:
                    if pattern.lower() in (port_info["description"] + port_info["port"]).lower():
                        return port_info["port"]

        # Return first available port
        return ports[0]["port"] if ports else None

    def connect(self, port: Optional[str] = None) -> bool:
        """
        Connect to serial port.
        
        Args:
            port: Override port (uses self.port if not specified)
            
        Returns:
            True if connection successful
        """
        if not PYSERIAL_AVAILABLE:
            logger.error("pyserial not installed")
            return False

        target_port = port or self.port
        if not target_port:
            target_port = self.detect_port()
            if not target_port:
                logger.error("No port specified and none detected")
                return False

        try:
            with self._lock:
                if self._serial and self._serial.is_open:
                    self._serial.close()

                self._serial = serial.Serial(
                    port=target_port,
                    baudrate=self.baudrate,
                    timeout=self.timeout,
                    write_timeout=self.write_timeout,
                )
                self.port = target_port
                self._running = True
                logger.info(f"Connected to {target_port} at {self.baudrate} baud")
                return True
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            return False

    def disconnect(self) -> bool:
        """Disconnect from serial port."""
        self._running = False
        try:
            with self._lock:
                if self._serial and self._serial.is_open:
                    self._serial.close()
                    self._serial = None
                logger.info("Disconnected from serial port")
                return True
        except Exception as e:
            logger.error(f"Disconnect failed: {e}")
            return False

    @property
    def is_connected(self) -> bool:
        """Check if connected to serial port."""
        return self._serial is not None and self._serial.is_open

    def send_ascii(self, message: str) -> bool:
        """
        Send ASCII message (newline terminated).
        
        Args:
            message: String to send
            
        Returns:
            True if sent successfully
        """
        if not self.is_connected:
            logger.error("Not connected")
            return False

        try:
            data = (message + "\n").encode("utf-8")
            with self._lock:
                self._serial.write(data)
                self._serial.flush()
            return True
        except Exception as e:
            logger.error(f"Send failed: {e}")
            return False

    def send_json(self, obj: dict) -> bool:
        """
        Send JSON object as ASCII.
        
        Args:
            obj: Dictionary to serialize and send
            
        Returns:
            True if sent successfully
        """
        try:
            message = json.dumps(obj)
            return self.send_ascii(message)
        except (TypeError, ValueError) as e:
            logger.error(f"JSON serialization failed: {e}")
            return False

    def send_binary(self, data: bytes, with_checksum: bool = True) -> bool:
        """
        Send binary data with optional checksum.
        
        Args:
            data: Raw bytes to send
            with_checksum: Append checksum byte
            
        Returns:
            True if sent successfully
        """
        if not self.is_connected:
            logger.error("Not connected")
            return False

        try:
            if with_checksum:
                checksum = _calculate_checksum(data)
                data = data + struct.pack("B", checksum)

            with self._lock:
                self._serial.write(data)
                self._serial.flush()
            return True
        except Exception as e:
            logger.error(f"Send failed: {e}")
            return False

    def read_ascii(self, timeout: Optional[float] = None) -> Optional[str]:
        """
        Read ASCII line (until newline).
        
        Args:
            timeout: Override read timeout (seconds)
            
        Returns:
            Received string or None
        """
        if not self.is_connected:
            return None

        try:
            old_timeout = self._serial.timeout
            if timeout is not None:
                self._serial.timeout = timeout

            line = self._serial.readline().decode("utf-8", errors="ignore").strip()
            self._serial.timeout = old_timeout
            return line if line else None
        except Exception as e:
            logger.error(f"Read failed: {e}")
            return None

    def read_json(self, timeout: Optional[float] = None) -> Optional[dict]:
        """
        Read and parse JSON response.
        
        Returns:
            Parsed dictionary or None
        """
        line = self.read_ascii(timeout)
        if not line:
            return None
        try:
            return json.loads(line)
        except json.JSONDecodeError:
            logger.warning(f"Invalid JSON: {line}")
            return None

    def read_binary(self, length: int, verify_checksum: bool = True) -> Optional[bytes]:
        """
        Read binary data.
        
        Args:
            length: Number of bytes to read (excluding checksum)
            verify_checksum: If True, read one extra byte and verify
            
        Returns:
            Data bytes or None
        """
        if not self.is_connected:
            return None

        try:
            to_read = length + (1 if verify_checksum else 0)
            data = self._serial.read(to_read)
            if len(data) < length:
                return None

            payload = data[:length]
            if verify_checksum and len(data) > length:
                expected = _calculate_checksum(payload)
                actual = data[length]
                if expected != actual:
                    logger.warning("Checksum mismatch")
                    return None
            return payload
        except Exception as e:
            logger.error(f"Read failed: {e}")
            return None
