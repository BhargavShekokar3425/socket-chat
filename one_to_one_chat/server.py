"""
One-to-One Chat Server (Terminal)
---------------------------------
Creates a TCP socket, binds to a specific IP:Port,
listens for one incoming client, then enables
bidirectional interactive messaging.

Usage:
    python server.py [--host HOST] [--port PORT]
"""

import socket
import threading
import sys
import os

# Allow imports from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.network_utils import (
    DEFAULT_HOST, DEFAULT_PORT_ONE_TO_ONE,
    BUFFER_SIZE, ENCODING, timestamp
)


class ChatServer:
    """Terminal-based one-to-one chat server."""

    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT_ONE_TO_ONE):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.conn = None
        self.running = False

    def start(self):
        """Bind, listen, and accept a single client connection."""
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(1)
        self.running = True

        print(f"╔══════════════════════════════════════════╗")
        print(f"║   One-to-One Chat Server                 ║")
        print(f"║   Listening on {self.host}:{self.port:<14}║")
        print(f"║   Waiting for a client to connect...     ║")
        print(f"╚══════════════════════════════════════════╝")

        self.conn, addr = self.server_socket.accept()
        print(f"\n✅  Client connected from {addr[0]}:{addr[1]}")
        print(f"    Type your messages below. Send 'exit' or 'quit' to end.\n")
        print("─" * 50)

        # Start receive thread
        recv_thread = threading.Thread(target=self._receive_messages, daemon=True)
        recv_thread.start()

        # Send messages from main thread
        self._send_messages()

    def _receive_messages(self):
        """Continuously receive messages from the client."""
        while self.running:
            try:
                data = self.conn.recv(BUFFER_SIZE)
                if not data:
                    print("\n⚠️  Client disconnected.")
                    self.running = False
                    break
                message = data.decode(ENCODING)
                if message.lower() in ("exit", "quit"):
                    print("\n⚠️  Client has left the chat.")
                    self.running = False
                    break
                print(f"\r  💬 Client [{timestamp()}]: {message}")
                print("  You: ", end="", flush=True)
            except (ConnectionResetError, OSError):
                if self.running:
                    print("\n⚠️  Connection lost.")
                self.running = False
                break

    def _send_messages(self):
        """Send messages from terminal input."""
        try:
            while self.running:
                msg = input("  You: ")
                if not self.running:
                    break
                if msg.lower() in ("exit", "quit"):
                    self.conn.send(msg.encode(ENCODING))
                    print("\n👋 You ended the chat. Goodbye!")
                    self.running = False
                    break
                self.conn.send(msg.encode(ENCODING))
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Chat ended.")
        finally:
            self._cleanup()

    def _cleanup(self):
        """Close all socket connections."""
        self.running = False
        if self.conn:
            try:
                self.conn.close()
            except OSError:
                pass
        try:
            self.server_socket.close()
        except OSError:
            pass


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="One-to-One Chat Server")
    parser.add_argument("--host", default=DEFAULT_HOST, help="Host IP address")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT_ONE_TO_ONE, help="Port number")
    args = parser.parse_args()

    server = ChatServer(args.host, args.port)
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n👋 Server shutting down.")
        server._cleanup()
