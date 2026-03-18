"""
Group Chat Server
=================
Multi-threaded TCP server that:
  • Accepts connections from multiple clients
  • Maintains a list of active connections
  • Broadcasts incoming messages to all other clients
  • Notifies everyone when a user joins or leaves

Usage:
    python server.py [--host HOST] [--port PORT]
"""

import socket
import threading
import json
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.network_utils import (
    DEFAULT_HOST, DEFAULT_PORT_GROUP,
    send_message, recv_message, timestamp
)


class GroupChatServer:
    """Multi-client group chat server."""

    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT_GROUP):
        self.host = host
        self.port = port
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.clients: dict[socket.socket, str] = {}    # socket → username
        self.lock = threading.Lock()
        self.running = False

    def start(self):
        """Start the server and accept connections."""
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)
        self.running = True

        print(f"╔══════════════════════════════════════════╗")
        print(f"║   Group Chat Server                      ║")
        print(f"║   Listening on {self.host}:{self.port:<14}║")
        print(f"║   Waiting for clients...                 ║")
        print(f"╚══════════════════════════════════════════╝\n")

        while self.running:
            try:
                client_sock, addr = self.server_socket.accept()
                threading.Thread(
                    target=self._handle_client,
                    args=(client_sock, addr),
                    daemon=True
                ).start()
            except OSError:
                break

    def _handle_client(self, client_sock: socket.socket, addr):
        """Handle a single client connection."""
        username = None
        try:
            # First message must be a join message with username
            first_msg = recv_message(client_sock)
            if not first_msg or first_msg.get("type") != "join":
                client_sock.close()
                return

            username = first_msg["username"]
            with self.lock:
                self.clients[client_sock] = username

            print(f"[{timestamp()}] ✅  {username} joined from {addr[0]}:{addr[1]}  "
                  f"(Online: {len(self.clients)})")

            # Notify everyone
            self._broadcast({
                "type": "system",
                "text": f"🟢 {username} has joined the chat!",
                "timestamp": timestamp()
            }, exclude=client_sock)

            # Send user list to the new client
            self._send_user_list()

            # Message loop
            while self.running:
                msg = recv_message(client_sock)
                if msg is None:
                    break
                if msg.get("type") == "chat":
                    print(f"[{timestamp()}] {username}: {msg['text']}")
                    self._broadcast({
                        "type": "chat",
                        "username": username,
                        "text": msg["text"],
                        "timestamp": timestamp()
                    }, exclude=client_sock)
                elif msg.get("type") == "leave":
                    break

        except (ConnectionResetError, BrokenPipeError, OSError):
            pass
        finally:
            # Clean up
            with self.lock:
                if client_sock in self.clients:
                    del self.clients[client_sock]
            try:
                client_sock.close()
            except OSError:
                pass

            if username:
                print(f"[{timestamp()}] ❌  {username} left.  (Online: {len(self.clients)})")
                self._broadcast({
                    "type": "system",
                    "text": f"🔴 {username} has left the chat.",
                    "timestamp": timestamp()
                })
                self._send_user_list()

    def _broadcast(self, message: dict, exclude: socket.socket = None):
        """Send a message to all connected clients, optionally excluding one."""
        with self.lock:
            clients_snapshot = list(self.clients.keys())
        for sock in clients_snapshot:
            if sock is exclude:
                continue
            try:
                send_message(sock, message)
            except (BrokenPipeError, OSError):
                pass

    def _send_user_list(self):
        """Broadcast the current user list to all clients."""
        with self.lock:
            users = list(self.clients.values())
        msg = {
            "type": "user_list",
            "users": users,
            "timestamp": timestamp()
        }
        with self.lock:
            clients_snapshot = list(self.clients.keys())
        for sock in clients_snapshot:
            try:
                send_message(sock, msg)
            except (BrokenPipeError, OSError):
                pass

    def stop(self):
        self.running = False
        try:
            self.server_socket.close()
        except OSError:
            pass


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Group Chat Server")
    parser.add_argument("--host", default=DEFAULT_HOST, help="Host IP")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT_GROUP, help="Port")
    args = parser.parse_args()

    server = GroupChatServer(args.host, args.port)
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n👋 Server shutting down.")
        server.stop()
