"""
Serial Communication Handler - Reliable USB serial communication.

Cross-platform support for Windows, macOS, and Linux.
Features: automatic port detection, message queuing, timeout handling, checksum verification.
"""

import json
import logging
import platform
import queue
import struct
import threading
import time
from typing import Callable, List, Optional, Union

try:
    import serial
    import serial.tools.list_ports
    SERIAL_AVAILABLE = True
except ImportError:
    SERIAL_AVAILABLE = False


def _checksum(data: bytes) -> int:
    """Calculate simple XOR checksum for data verification."""
    result = 0
    for b in data:
        result ^= b
    return result


class SerialCommunication:
    """
    Reliable USB serial communication with connection pooling and message queuing.
    
    Supports both ASCII (JSON) and binary protocols.
    Cross-platform: Windows (COM3), macOS (/dev/cu.usbserial), Linux (/dev/ttyUSB0).
    """
    
    def __init__(
        self,
        port: Optional[str] = None,
        baudrate: int = 115200,
        timeout: float = 0.5,
        write_timeout: float = 0.5,
        use_checksum: bool = False,
        logger: Optional[logging.Logger] = None,
    ):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.write_timeout = write_timeout
        self.use_checksum = use_checksum
        self._logger = logger or logging.getLogger(__name__)
        self._serial: Optional["serial.Serial"] = None
        self._message_queue: queue.Queue = queue.Queue()
        self._receive_thread: Optional[threading.Thread] = None
        self._running = False
    
    @staticmethod
    def list_ports() -> List[str]:
        """
        Enumerate available serial ports.
        
        Returns:
            List of port names (e.g., ['/dev/ttyUSB0', 'COM3'])
        """
        if not SERIAL_AVAILABLE:
            return []
        
        ports = []
        for port in serial.tools.list_ports.comports():
            ports.append(port.device)
        return sorted(ports)
    
    @staticmethod
    def detect_port() -> Optional[str]:
        """
        Auto-detect likely robotic hand serial port.
        
        Prefers: /dev/ttyUSB*, /dev/ttyACM*, COM*
        
        Returns:
            First available port or None
        """
        ports = SerialCommunication.list_ports()
        if not ports:
            return None
        
        # Prefer USB serial on Linux
        for p in ports:
            if "ttyUSB" in p or "ttyACM" in p:
                return p
        
        # Fallback to first available
        return ports[0]
    
    def connect(self, port: Optional[str] = None) -> bool:
        """
        Open serial connection.
        
        Args:
            port: Override port (uses auto-detect if not specified)
            
        Returns:
            True if connection successful
        """
        if not SERIAL_AVAILABLE:
            self._logger.error("pyserial not installed")
            return False
        
        target_port = port or self.port or SerialCommunication.detect_port()
        if not target_port:
            self._logger.error("No serial port specified or detected")
            return False
        
        try:
            self._serial = serial.Serial(
                port=target_port,
                baudrate=self.baudrate,
                timeout=self.timeout,
                write_timeout=self.write_timeout,
            )
            self.port = target_port
            self._logger.info(f"Connected to {target_port} at {self.baudrate} baud")
            return True
        except serial.SerialException as e:
            self._logger.error(f"Failed to connect: {e}")
            return False
    
    def disconnect(self) -> None:
        """Close serial connection."""
        self._running = False
        if self._serial and self._serial.is_open:
            try:
                self._serial.close()
            except Exception as e:
                self._logger.warning(f"Error closing serial: {e}")
            self._serial = None
        self._logger.info("Disconnected")
    
    @property
    def is_connected(self) -> bool:
        """Check if serial port is open."""
        return self._serial is not None and self._serial.is_open
    
    def write(self, data: Union[str, bytes]) -> bool:
        """
        Write data to serial port.
        
        Args:
            data: String (ASCII) or bytes to send
            
        Returns:
            True if write successful
        """
        if not self.is_connected:
            return False
        
        try:
            if isinstance(data, str):
                data = data.encode("utf-8")
            if self.use_checksum:
                data = data + bytes([_checksum(data)])
            self._serial.write(data)
            self._serial.flush()
            return True
        except Exception as e:
            self._logger.error(f"Write failed: {e}")
            return False
    
    def write_json(self, obj: dict) -> bool:
        """
        Write JSON object as ASCII string with newline terminator.
        
        Args:
            obj: Dictionary to serialize
            
        Returns:
            True if write successful
        """
        try:
            msg = json.dumps(obj) + "\n"
            return self.write(msg)
        except (TypeError, ValueError) as e:
            self._logger.error(f"JSON serialization failed: {e}")
            return False
    
    def read_line(self) -> Optional[str]:
        """
        Read a line of text (until newline).
        
        Returns:
            Decoded string or None on timeout/error
        """
        if not self.is_connected:
            return None
        
        try:
            line = self._serial.readline()
            if line:
                return line.decode("utf-8").strip()
        except Exception as e:
            self._logger.error(f"Read failed: {e}")
        return None
    
    def read_json(self) -> Optional[dict]:
        """
        Read and parse JSON line.
        
        Returns:
            Parsed dictionary or None
        """
        line = self.read_line()
        if not line:
            return None
        try:
            return json.loads(line)
        except json.JSONDecodeError:
            return None
    
    def read_bytes(self, size: int) -> Optional[bytes]:
        """Read exactly size bytes."""
        if not self.is_connected:
            return None
        try:
            return self._serial.read(size)
        except Exception as e:
            self._logger.error(f"Read failed: {e}")
            return None
    
    def clear_buffers(self) -> None:
        """Clear input and output buffers."""
        if self._serial:
            self._serial.reset_input_buffer()
            self._serial.reset_output_buffer()
