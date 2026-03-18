"""
Shared network utilities for the Socket Chat Application.
Provides common constants and helper functions used by both
one-to-one and group chat modules.
"""

import socket
import struct
import json
from datetime import datetime

# ──────────────────────────────────────────────
# Default Configuration
# ──────────────────────────────────────────────
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT_ONE_TO_ONE = 5000
DEFAULT_PORT_GROUP = 5001
BUFFER_SIZE = 4096
ENCODING = "utf-8"

# ──────────────────────────────────────────────
# Message Protocol
# ──────────────────────────────────────────────
# Messages are sent as: [4-byte length][JSON payload]
# This ensures complete message delivery over TCP.

def send_message(sock: socket.socket, data: dict) -> None:
    """Send a JSON-encoded message with a length prefix."""
    payload = json.dumps(data).encode(ENCODING)
    length = struct.pack("!I", len(payload))
    sock.sendall(length + payload)


def recv_message(sock: socket.socket) -> dict | None:
    """Receive a length-prefixed JSON message. Returns None on disconnect."""
    raw_length = _recv_exact(sock, 4)
    if raw_length is None:
        return None
    length = struct.unpack("!I", raw_length)[0]
    raw_payload = _recv_exact(sock, length)
    if raw_payload is None:
        return None
    return json.loads(raw_payload.decode(ENCODING))


def _recv_exact(sock: socket.socket, num_bytes: int) -> bytes | None:
    """Receive exactly num_bytes from the socket."""
    data = b""
    while len(data) < num_bytes:
        chunk = sock.recv(num_bytes - len(data))
        if not chunk:
            return None
        data += chunk
    return data


def timestamp() -> str:
    """Return a formatted timestamp string."""
    return datetime.now().strftime("%H:%M:%S")


def get_local_ip() -> str:
    """Attempt to determine the machine's LAN IP address."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"
