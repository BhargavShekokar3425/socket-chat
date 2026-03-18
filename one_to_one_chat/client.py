"""
One-to-One Chat Client (Terminal)
---------------------------------
Connects to the chat server and enables
bidirectional interactive messaging.

Usage:
    python client.py [--host HOST] [--port PORT]
"""

import socket
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.network_utils import (
    DEFAULT_HOST, DEFAULT_PORT_ONE_TO_ONE,
    BUFFER_SIZE, ENCODING, timestamp
)


class ChatClient:
    """Terminal-based one-to-one chat client."""

    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT_ONE_TO_ONE):
        self.host = host
        self.port = port
        self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.running = False

    def connect(self):
        """Connect to the server and start chatting."""
        try:
            self.client_socket.connect((self.host, self.port))
        except ConnectionRefusedError:
            print(f"❌ Could not connect to {self.host}:{self.port}. Is the server running?")
            return

        self.running = True
        print(f"╔══════════════════════════════════════════╗")
        print(f"║   One-to-One Chat Client                 ║")
        print(f"║   Connected to {self.host}:{self.port:<14}║")
        print(f"║   Type your messages below.              ║")
        print(f"║   Send 'exit' or 'quit' to end.          ║")
        print(f"╚══════════════════════════════════════════╝\n")
        print("─" * 50)

        recv_thread = threading.Thread(target=self._receive_messages, daemon=True)
        recv_thread.start()
        self._send_messages()

    def _receive_messages(self):
        """Continuously receive messages from the server."""
        while self.running:
            try:
                data = self.client_socket.recv(BUFFER_SIZE)
                if not data:
                    print("\n⚠️  Server disconnected.")
                    self.running = False
                    break
                message = data.decode(ENCODING)
                if message.lower() in ("exit", "quit"):
                    print("\n⚠️  Server has left the chat.")
                    self.running = False
                    break
                print(f"\r  💬 Server [{timestamp()}]: {message}")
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
                    self.client_socket.send(msg.encode(ENCODING))
                    print("\n👋 You ended the chat. Goodbye!")
                    self.running = False
                    break
                self.client_socket.send(msg.encode(ENCODING))
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Chat ended.")
        finally:
            self._cleanup()

    def _cleanup(self):
        self.running = False
        try:
            self.client_socket.close()
        except OSError:
            pass


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="One-to-One Chat Client")
    parser.add_argument("--host", default=DEFAULT_HOST, help="Server IP address")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT_ONE_TO_ONE, help="Server port")
    args = parser.parse_args()

    client = ChatClient(args.host, args.port)
    try:
        client.connect()
    except KeyboardInterrupt:
        print("\n👋 Client shutting down.")
        client._cleanup()
