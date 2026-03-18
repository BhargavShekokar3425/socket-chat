"""
One-to-One Chat — GUI Client (Tkinter)
=======================================
A modern, dark-themed chat GUI that can run as either
a server (host) or a client (connect) for 1:1 messaging.

Usage:
    python gui_client.py
"""

import socket
import threading
import sys
import os
import tkinter as tk
from tkinter import font as tkfont
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.network_utils import (
    DEFAULT_HOST, DEFAULT_PORT_ONE_TO_ONE,
    BUFFER_SIZE, ENCODING
)

# ═══════════════════════════════════════════════
# Color Palette — Modern Dark Theme
# ═══════════════════════════════════════════════
BG_DARK       = "#0f0f1a"
BG_SECONDARY  = "#1a1a2e"
BG_TERTIARY   = "#16213e"
ACCENT        = "#6c63ff"
ACCENT_HOVER  = "#7f78ff"
ACCENT_2      = "#00d2ff"
TEXT_LIGHT     = "#e8e8f0"
TEXT_MUTED     = "#8888aa"
SENT_BUBBLE   = "#6c63ff"
RECV_BUBBLE   = "#2a2a4a"
SUCCESS       = "#00e676"
ERROR         = "#ff5252"
BORDER_COLOR  = "#2a2a4a"
INPUT_BG      = "#1e1e35"


class OneToOneChatGUI:
    """Modern tkinter GUI for one-to-one socket chat."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("💬 SocketChat — One-to-One")
        self.root.geometry("520x720")
        self.root.minsize(420, 550)
        self.root.configure(bg=BG_DARK)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # Network state
        self.sock = None
        self.conn = None  # server mode only
        self.is_server = False
        self.connected = False

        # Fonts
        self._setup_fonts()
        # Build UI
        self._build_connection_screen()

    # ───── Fonts ──────────────────────────────
    def _setup_fonts(self):
        self.font_title = tkfont.Font(family="Helvetica", size=22, weight="bold")
        self.font_subtitle = tkfont.Font(family="Helvetica", size=11)
        self.font_body = tkfont.Font(family="Helvetica", size=12)
        self.font_small = tkfont.Font(family="Helvetica", size=9)
        self.font_input = tkfont.Font(family="Helvetica", size=13)
        self.font_btn = tkfont.Font(family="Helvetica", size=12, weight="bold")
        self.font_msg = tkfont.Font(family="Helvetica", size=12)
        self.font_time = tkfont.Font(family="Helvetica", size=8)

    # ─────────────────────────────────────────
    # CONNECTION SCREEN
    # ─────────────────────────────────────────
    def _build_connection_screen(self):
        self.conn_frame = tk.Frame(self.root, bg=BG_DARK)
        self.conn_frame.pack(fill="both", expand=True)

        # Spacer
        tk.Frame(self.conn_frame, bg=BG_DARK, height=60).pack()

        # Logo / Title
        tk.Label(self.conn_frame, text="💬", font=("Helvetica", 48),
                 bg=BG_DARK, fg=TEXT_LIGHT).pack()
        tk.Label(self.conn_frame, text="SocketChat", font=self.font_title,
                 bg=BG_DARK, fg=TEXT_LIGHT).pack(pady=(5, 2))
        tk.Label(self.conn_frame, text="One-to-One  •  Real-Time  •  Encrypted Vibes",
                 font=self.font_small, bg=BG_DARK, fg=TEXT_MUTED).pack(pady=(0, 30))

        # Card
        card = tk.Frame(self.conn_frame, bg=BG_SECONDARY, highlightbackground=BORDER_COLOR,
                        highlightthickness=1)
        card.pack(padx=40, fill="x")
        inner = tk.Frame(card, bg=BG_SECONDARY)
        inner.pack(padx=25, pady=25)

        # Host input
        tk.Label(inner, text="HOST IP", font=self.font_small, bg=BG_SECONDARY,
                 fg=TEXT_MUTED, anchor="w").pack(fill="x")
        self.host_entry = tk.Entry(inner, font=self.font_input, bg=INPUT_BG,
                                   fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                                   relief="flat", bd=0)
        self.host_entry.insert(0, DEFAULT_HOST)
        self.host_entry.pack(fill="x", ipady=8, pady=(2, 12))

        # Port input
        tk.Label(inner, text="PORT", font=self.font_small, bg=BG_SECONDARY,
                 fg=TEXT_MUTED, anchor="w").pack(fill="x")
        self.port_entry = tk.Entry(inner, font=self.font_input, bg=INPUT_BG,
                                   fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                                   relief="flat", bd=0)
        self.port_entry.insert(0, str(DEFAULT_PORT_ONE_TO_ONE))
        self.port_entry.pack(fill="x", ipady=8, pady=(2, 18))

        # Buttons
        btn_frame = tk.Frame(inner, bg=BG_SECONDARY)
        btn_frame.pack(fill="x")

        self.host_btn = tk.Button(
            btn_frame, text="🖥  HOST", font=self.font_btn,
            bg=ACCENT, fg="white", activebackground=ACCENT_HOVER,
            activeforeground="white", relief="flat", cursor="hand2",
            command=self._start_server
        )
        self.host_btn.pack(side="left", expand=True, fill="x", ipady=10, padx=(0, 5))

        self.join_btn = tk.Button(
            btn_frame, text="🔗  JOIN", font=self.font_btn,
            bg=BG_TERTIARY, fg=ACCENT_2, activebackground="#1c2e50",
            activeforeground=ACCENT_2, relief="flat", cursor="hand2",
            command=self._connect_client
        )
        self.join_btn.pack(side="right", expand=True, fill="x", ipady=10, padx=(5, 0))

        # Status label
        self.status_label = tk.Label(self.conn_frame, text="", font=self.font_small,
                                     bg=BG_DARK, fg=TEXT_MUTED)
        self.status_label.pack(pady=(16, 0))

    # ─────────────────────────────────────────
    # CHAT SCREEN
    # ─────────────────────────────────────────
    def _build_chat_screen(self):
        self.chat_frame = tk.Frame(self.root, bg=BG_DARK)
        self.chat_frame.pack(fill="both", expand=True)

        # ── Header ──
        header = tk.Frame(self.chat_frame, bg=BG_SECONDARY, height=60)
        header.pack(fill="x")
        header.pack_propagate(False)

        role = "Server" if self.is_server else "Client"
        peer = "Client" if self.is_server else "Server"

        hdr_inner = tk.Frame(header, bg=BG_SECONDARY)
        hdr_inner.pack(fill="both", expand=True, padx=15)

        # Online dot + name
        dot = tk.Canvas(hdr_inner, width=12, height=12, bg=BG_SECONDARY,
                        highlightthickness=0)
        dot.create_oval(2, 2, 12, 12, fill=SUCCESS, outline="")
        dot.pack(side="left", padx=(0, 8), pady=20)

        tk.Label(hdr_inner, text=f"Chatting with {peer}", font=self.font_body,
                 bg=BG_SECONDARY, fg=TEXT_LIGHT).pack(side="left")

        tk.Label(hdr_inner, text=f"You are: {role}", font=self.font_small,
                 bg=BG_SECONDARY, fg=TEXT_MUTED).pack(side="right")

        # ── Messages area ──
        msg_container = tk.Frame(self.chat_frame, bg=BG_DARK)
        msg_container.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(msg_container, bg=BG_DARK, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(msg_container, orient="vertical",
                                      command=self.canvas.yview)
        self.msg_inner = tk.Frame(self.canvas, bg=BG_DARK)

        self.msg_inner.bind("<Configure>",
                            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.msg_inner, anchor="nw",
                                  tags="msg_window")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # Ensure inner frame stretches
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        # Mouse-wheel scrolling
        self.canvas.bind_all("<MouseWheel>",
                             lambda e: self.canvas.yview_scroll(-1 * (e.delta // 120), "units"))
        self.canvas.bind_all("<Button-4>",
                             lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>",
                             lambda e: self.canvas.yview_scroll(1, "units"))

        # ── Input bar ──
        input_bar = tk.Frame(self.chat_frame, bg=BG_SECONDARY, height=60)
        input_bar.pack(fill="x", side="bottom")
        input_bar.pack_propagate(False)

        bar_inner = tk.Frame(input_bar, bg=BG_SECONDARY)
        bar_inner.pack(fill="both", expand=True, padx=12, pady=10)

        self.msg_entry = tk.Entry(bar_inner, font=self.font_input, bg=INPUT_BG,
                                  fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                                  relief="flat", bd=0)
        self.msg_entry.pack(side="left", fill="both", expand=True, ipady=8, padx=(0, 8))
        self.msg_entry.bind("<Return>", lambda e: self._send_message())
        self.msg_entry.focus_set()

        send_btn = tk.Button(bar_inner, text="  ➤  ", font=self.font_btn,
                             bg=ACCENT, fg="white", relief="flat",
                             activebackground=ACCENT_HOVER, cursor="hand2",
                             command=self._send_message)
        send_btn.pack(side="right", ipady=6)

        # System message
        self._add_system_message("🔗  Connection established. Start chatting!")

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig("msg_window", width=event.width)

    # ─────────────────────────────────────────
    # Message Bubbles
    # ─────────────────────────────────────────
    def _add_message(self, text: str, sent: bool):
        """Add a chat bubble to the message area."""
        row = tk.Frame(self.msg_inner, bg=BG_DARK)
        row.pack(fill="x", padx=12, pady=4)

        anchor = "e" if sent else "w"
        bg = SENT_BUBBLE if sent else RECV_BUBBLE
        fg = "white" if sent else TEXT_LIGHT
        label_who = "You" if sent else ("Client" if self.is_server else "Server")

        bubble_frame = tk.Frame(row, bg=bg)
        bubble_frame.pack(anchor=anchor, padx=4)

        # Name label
        tk.Label(bubble_frame, text=label_who, font=self.font_small,
                 bg=bg, fg=TEXT_MUTED if not sent else "#c8c3ff",
                 anchor="w").pack(fill="x", padx=10, pady=(6, 0))

        # Message text
        msg_label = tk.Label(bubble_frame, text=text, font=self.font_msg,
                             bg=bg, fg=fg, wraplength=300, justify="left",
                             anchor="w")
        msg_label.pack(fill="x", padx=10, pady=(2, 2))

        # Timestamp
        tk.Label(bubble_frame, text=datetime.now().strftime("%H:%M"),
                 font=self.font_time, bg=bg, fg=TEXT_MUTED,
                 anchor="e").pack(fill="x", padx=10, pady=(0, 6))

        self._scroll_to_bottom()

    def _add_system_message(self, text: str):
        """Add a centered system/info message."""
        row = tk.Frame(self.msg_inner, bg=BG_DARK)
        row.pack(fill="x", padx=12, pady=8)
        tk.Label(row, text=text, font=self.font_small, bg=BG_DARK,
                 fg=TEXT_MUTED).pack()
        self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        self.root.update_idletasks()
        self.canvas.yview_moveto(1.0)

    # ─────────────────────────────────────────
    # Networking
    # ─────────────────────────────────────────
    def _start_server(self):
        host = self.host_entry.get().strip()
        port = int(self.port_entry.get().strip())
        self.is_server = True
        self.status_label.config(text="⏳ Waiting for a client to connect...", fg=ACCENT_2)
        self.host_btn.config(state="disabled")
        self.join_btn.config(state="disabled")

        def _server_thread():
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                self.sock.bind((host, port))
                self.sock.listen(1)
                self.conn, addr = self.sock.accept()
                self.connected = True
                self.root.after(0, self._switch_to_chat)
                self._receive_loop(self.conn)
            except Exception as e:
                self.root.after(0, lambda: self.status_label.config(
                    text=f"❌ Error: {e}", fg=ERROR))
                self.root.after(0, lambda: self.host_btn.config(state="normal"))
                self.root.after(0, lambda: self.join_btn.config(state="normal"))

        threading.Thread(target=_server_thread, daemon=True).start()

    def _connect_client(self):
        host = self.host_entry.get().strip()
        port = int(self.port_entry.get().strip())
        self.is_server = False
        self.status_label.config(text="⏳ Connecting...", fg=ACCENT_2)
        self.host_btn.config(state="disabled")
        self.join_btn.config(state="disabled")

        def _client_thread():
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.connect((host, port))
                self.conn = self.sock
                self.connected = True
                self.root.after(0, self._switch_to_chat)
                self._receive_loop(self.sock)
            except Exception as e:
                self.root.after(0, lambda: self.status_label.config(
                    text=f"❌ {e}", fg=ERROR))
                self.root.after(0, lambda: self.host_btn.config(state="normal"))
                self.root.after(0, lambda: self.join_btn.config(state="normal"))

        threading.Thread(target=_client_thread, daemon=True).start()

    def _switch_to_chat(self):
        self.conn_frame.destroy()
        self._build_chat_screen()

    def _receive_loop(self, sock):
        while self.connected:
            try:
                data = sock.recv(BUFFER_SIZE)
                if not data:
                    self.root.after(0, lambda: self._add_system_message(
                        "⚠️  Peer disconnected."))
                    self.connected = False
                    break
                msg = data.decode(ENCODING)
                if msg.lower() in ("exit", "quit"):
                    self.root.after(0, lambda: self._add_system_message(
                        "⚠️  Peer has left the chat."))
                    self.connected = False
                    break
                self.root.after(0, lambda m=msg: self._add_message(m, sent=False))
            except (ConnectionResetError, OSError):
                if self.connected:
                    self.root.after(0, lambda: self._add_system_message(
                        "⚠️  Connection lost."))
                self.connected = False
                break

    def _send_message(self):
        if not self.connected:
            return
        msg = self.msg_entry.get().strip()
        if not msg:
            return
        self.msg_entry.delete(0, "end")
        try:
            target = self.conn if self.is_server else self.sock
            target.send(msg.encode(ENCODING))
            if msg.lower() in ("exit", "quit"):
                self._add_system_message("👋 You left the chat.")
                self.connected = False
                return
            self._add_message(msg, sent=True)
        except (BrokenPipeError, OSError):
            self._add_system_message("⚠️  Failed to send message.")

    # ─────────────────────────────────────────
    def _on_close(self):
        self.connected = False
        if self.conn:
            try:
                self.conn.close()
            except OSError:
                pass
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = OneToOneChatGUI()
    app.run()
