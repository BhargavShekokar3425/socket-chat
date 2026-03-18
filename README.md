# 🌐 SocketChat — Python Socket Chat Application

A premium, interactive chat application built with **Python sockets** and **Tkinter GUI**, featuring both **one-to-one** and **group chat** modes. Developed as part of a Computer Networks lab to demonstrate real-world socket programming concepts.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Sockets](https://img.shields.io/badge/Sockets-TCP-00897B?style=for-the-badge)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-FF6F00?style=for-the-badge)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)

---

## 📁 Project Structure

```
socket-chat-app/
│
├── one_to_one_chat/             # Question 1: One-to-One Chat
│   ├── __init__.py
│   ├── server.py                # TCP server (terminal)
│   ├── client.py                # TCP client (terminal)
│   └── gui_client.py            # 🖥️ Tkinter GUI (Host or Join)
│
├── group_chat/                  # Question 2: Group Chat
│   ├── __init__.py
│   ├── server.py                # Multi-threaded TCP server
│   ├── client.py                # Terminal client
│   └── gui_client.py            # 🖥️ Tkinter GUI with sidebar
│
├── utils/
│   ├── __init__.py
│   └── network_utils.py         # Shared protocol & utilities
│
├── requirements.txt             # Dependencies (stdlib only)
└── README.md                    # This file
```

---

## ✨ Features

### 🔹 One-to-One Chat (Question 1)

| Feature | Description |
|---------|-------------|
| **TCP Socket** | Reliable connection using `socket.AF_INET` + `socket.SOCK_STREAM` |
| **Bidirectional Messaging** | Both server & client can send/receive simultaneously |
| **Threading** | Separate thread for receiving; main thread for sending |
| **Graceful Shutdown** | Type `exit` or `quit` to close cleanly |
| **GUI Mode** | Modern dark-themed Tkinter interface with message bubbles |
| **Dual Role** | GUI can act as **Host** (server) or **Join** (client) |

### 🔹 Group Chat (Question 2)

| Feature | Description |
|---------|-------------|
| **Multi-Client** | Server handles unlimited concurrent connections |
| **Broadcasting** | Messages from one client sent to all others |
| **Usernames** | Each client registers a username on connection |
| **Join/Leave Alerts** | System notifications when users join or leave |
| **Online Users Sidebar** | Live-updating list of connected users |
| **Color-Coded Names** | Each username gets a unique, deterministic color |
| **JSON Protocol** | Length-prefixed JSON for reliable message framing |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+** (uses `dict | None` type hint syntax)
- **Tkinter** (usually bundled with Python; on Linux: `sudo apt install python3-tk`)

### Installation

```bash
# Clone or navigate to the project
cd socket-chat-app

# No pip install needed — uses only standard library!
# Verify tkinter is available:
python3 -c "import tkinter; print('Tkinter OK')"
```

---

## 📖 How to Run

### 🔹 Question 1: One-to-One Chat

#### Option A: Terminal Mode

**Terminal 1 — Start the Server:**
```bash
cd one_to_one_chat
python3 server.py
# or with custom host/port:
python3 server.py --host 0.0.0.0 --port 6000
```

**Terminal 2 — Start the Client:**
```bash
cd one_to_one_chat
python3 client.py
# or with custom host/port:
python3 client.py --host 127.0.0.1 --port 6000
```

#### Option B: GUI Mode (Recommended ⭐)

**Window 1 — Host:**
```bash
cd one_to_one_chat
python3 gui_client.py
# Click "🖥 HOST" to start the server
```

**Window 2 — Join:**
```bash
cd one_to_one_chat
python3 gui_client.py
# Click "🔗 JOIN" to connect as a client
```

---

### 🔹 Question 2: Group Chat

#### Step 1: Start the Server
```bash
cd group_chat
python3 server.py
# or: python3 server.py --host 0.0.0.0 --port 7000
```

#### Step 2: Launch Clients

**Terminal Mode:**
```bash
cd group_chat
python3 client.py --name Alice
python3 client.py --name Bob
python3 client.py --name Charlie
```

**GUI Mode (Recommended ⭐):**
```bash
cd group_chat
python3 gui_client.py
# Enter username, IP, port → click "⚡ JOIN CHAT"
# Launch multiple instances for different users!
```

---

## 🎨 GUI Screenshots

### One-to-One Chat GUI
- **Login Screen**: Choose to Host or Join with IP/Port configuration
- **Chat Screen**: Dark-themed message bubbles with timestamps, online indicator

### Group Chat GUI
- **Login Screen**: Enter username, server IP, and port
- **Chat Screen**: Message bubbles with color-coded usernames, online users sidebar with live count, system notifications for joins/leaves

---

## 🔧 Technical Architecture

### Network Protocol

```
┌─────────────────────────────────────────────┐
│              Application Layer              │
│  ┌─────────────────────────────────────────┐│
│  │  JSON Message Protocol                  ││
│  │  ┌──────────┬──────────────────────┐    ││
│  │  │ 4 bytes  │   JSON payload       │    ││
│  │  │ (length) │   (UTF-8 encoded)    │    ││
│  │  └──────────┴──────────────────────┘    ││
│  └─────────────────────────────────────────┘│
├─────────────────────────────────────────────┤
│              Transport Layer                │
│              TCP (SOCK_STREAM)              │
├─────────────────────────────────────────────┤
│              Network Layer                  │
│              IPv4 (AF_INET)                 │
└─────────────────────────────────────────────┘
```

### Message Types (Group Chat)

| Type | Direction | Fields |
|------|-----------|--------|
| `join` | Client → Server | `username` |
| `chat` | Bidirectional | `username`, `text`, `timestamp` |
| `system` | Server → Client | `text`, `timestamp` |
| `user_list` | Server → Client | `users[]`, `timestamp` |
| `leave` | Client → Server | — |

### Threading Model

```
Server Process
├── Main Thread: accept() loop
├── Client-1 Thread: recv → broadcast
├── Client-2 Thread: recv → broadcast
└── Client-N Thread: recv → broadcast

Client Process (GUI)
├── Main Thread: Tkinter event loop (UI)
└── Recv Thread: receive messages → root.after() → update UI
```

---

## 🔑 Key Socket Functions Used

| Function | Purpose |
|----------|---------|
| `socket.socket(AF_INET, SOCK_STREAM)` | Create a TCP/IPv4 socket |
| `bind((host, port))` | Associate socket with an address |
| `listen(n)` | Enable server to accept connections |
| `accept()` | Wait for and accept an incoming connection |
| `connect((host, port))` | Client connects to server |
| `send(data)` / `sendall(data)` | Transmit data |
| `recv(bufsize)` | Receive data |
| `close()` | Close the socket |
| `setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)` | Allow address reuse |

---

## 🛡️ Error Handling

- **Connection Refused**: Friendly message if server is not running
- **Peer Disconnect**: Detects broken connections and notifies the user
- **Graceful Shutdown**: `exit`/`quit` commands, window close, or `Ctrl+C`
- **Thread Safety**: `threading.Lock()` protects shared client list on server

---

## 📋 Concepts Demonstrated

1. **Socket Programming** — Creating, binding, listening, accepting, connecting
2. **Client-Server Model** — Clear separation of roles
3. **TCP Protocol** — Reliable, connection-oriented communication
4. **Multi-threading** — Concurrent handling of multiple clients
5. **Message Framing** — Length-prefixed protocol for reliable delivery
6. **GUI Programming** — Interactive interfaces with Tkinter
7. **Graceful Termination** — Proper resource cleanup on exit
8. **Broadcasting** — One-to-many message distribution

---

## 🤝 Contributing

This is a lab project for educational purposes. Feel free to fork and extend!

---

## 📜 License

MIT License — use freely for learning and projects.

---

<div align="center">

**Built with ❤️ using Python Sockets & Tkinter**

*Computer Networks Lab — Socket Programming Assignment*

</div>
