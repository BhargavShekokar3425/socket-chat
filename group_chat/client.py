"""
Group Chat Client (Terminal)
============================
Connects to the group chat server, sends a username,
then enables real-time group messaging from the terminal.

Usage:
    python client.py [--host HOST] [--port PORT] [--name NAME]
"""

import socket
import threading
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.network_utils import (
    DEFAULT_HOST, DEFAULT_PORT_GROUP,
    send_message, recv_message, timestamp
)


class GroupChatClient:
    """Terminal-based group chat client."""

    def __init__(self, host: str, port: int, username: str):
        self.host = host
        self.port = port
        self.username = username
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.running = False

    def connect(self):
        try:
            self.sock.connect((self.host, self.port))
        except ConnectionRefusedError:
            print(f"❌ Could not connect to {self.host}:{self.port}. Is the server running?")
            return

        self.running = True

        # Send join message
        send_message(self.sock, {"type": "join", "username": self.username})

        print(f"╔══════════════════════════════════════════╗")
        print(f"║   Group Chat — {self.username:<25}║")
        print(f"║   Connected to {self.host}:{self.port:<14}║")
        print(f"║   Type 'exit' to leave.                  ║")
        print(f"╚══════════════════════════════════════════╝\n")

        recv_thread = threading.Thread(target=self._receive, daemon=True)
        recv_thread.start()
        self._send_loop()

    def _receive(self):
        while self.running:
            msg = recv_message(self.sock)
            if msg is None:
                print("\n⚠️  Disconnected from server.")
                self.running = False
                break
            if msg["type"] == "chat":
                print(f"\r  💬 {msg['username']} [{msg['timestamp']}]: {msg['text']}")
                print("  You: ", end="", flush=True)
            elif msg["type"] == "system":
                print(f"\r  📢 {msg['text']}")
                print("  You: ", end="", flush=True)
            elif msg["type"] == "user_list":
                users = ", ".join(msg["users"])
                print(f"\r  👥 Online: {users}")
                print("  You: ", end="", flush=True)

    def _send_loop(self):
        try:
            while self.running:
                msg = input("  You: ")
                if not self.running:
                    break
                if msg.lower() in ("exit", "quit"):
                    send_message(self.sock, {"type": "leave"})
                    print("👋 Goodbye!")
                    self.running = False
                    break
                send_message(self.sock, {"type": "chat", "text": msg})
        except (EOFError, KeyboardInterrupt):
            print("\n👋 Goodbye!")
        finally:
            self.running = False
            try:
                self.sock.close()
            except OSError:
                pass


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Group Chat Client")
    parser.add_argument("--host", default=DEFAULT_HOST, help="Server IP")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT_GROUP, help="Server port")
    parser.add_argument("--name", default=None, help="Your username")
    args = parser.parse_args()

    username = args.name or input("Enter your username: ").strip()
    if not username:
        username = "Anonymous"

    client = GroupChatClient(args.host, args.port, username)
    try:
        client.connect()
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
