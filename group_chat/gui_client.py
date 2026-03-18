"""
Group Chat — GUI Client (Tkinter)
==================================
A premium dark-themed group chat GUI featuring:
  • Username login screen with animated gradient feel
  • Real-time message display with color-coded usernames
  • Online users sidebar with live count
  • Message bubbles with timestamps
  • Join/leave system notifications
  • Smooth scrolling and responsive layout

Usage:
    python gui_client.py
"""

import socket
import threading
import hashlib
import sys
import os
import tkinter as tk
from tkinter import font as tkfont
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.network_utils import (
    DEFAULT_HOST, DEFAULT_PORT_GROUP,
    send_message, recv_message
)

# ═══════════════════════════════════════════════
# Color Palette — Cyberpunk Dark
# ═══════════════════════════════════════════════
BG_DARK       = "#0a0a1a"
BG_SECONDARY  = "#12122a"
BG_SIDEBAR    = "#0e0e22"
BG_HEADER     = "#14142e"
ACCENT        = "#7c4dff"
ACCENT_HOVER  = "#9c7cff"
ACCENT_2      = "#00e5ff"
ACCENT_3      = "#ff6090"
TEXT_LIGHT     = "#eaeaf5"
TEXT_MUTED     = "#6a6a9a"
TEXT_WHITE     = "#ffffff"
RECV_BUBBLE   = "#1e1e3a"
SYSTEM_BG     = "#0d0d1e"
SUCCESS       = "#00e676"
ERROR_COLOR   = "#ff4444"
ONLINE_DOT    = "#00e676"
BORDER_COLOR  = "#222250"
INPUT_BG      = "#18183a"
SCROLLBAR_BG  = "#1a1a35"

# Color palette for diverse username colors
USERNAME_COLORS = [
    "#ff6b6b", "#ffd93d", "#6bcb77", "#4d96ff",
    "#ff6eb4", "#a855f7", "#00d2ff", "#ff8c42",
    "#38ef7d", "#e040fb", "#ffa726", "#66bb6a",
    "#ef5350", "#ab47bc", "#29b6f6", "#ffca28",
]


def username_color(name: str) -> str:
    """Deterministic color assignment based on username hash."""
    h = int(hashlib.md5(name.encode()).hexdigest(), 16)
    return USERNAME_COLORS[h % len(USERNAME_COLORS)]


class GroupChatGUI:
    """Premium tkinter GUI for group chat."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🌐 SocketChat — Group")
        self.root.geometry("820x680")
        self.root.minsize(650, 500)
        self.root.configure(bg=BG_DARK)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        # State
        self.sock = None
        self.username = ""
        self.connected = False
        self.online_users: list[str] = []

        self._setup_fonts()
        self._build_login_screen()

    # ─── Fonts ────────────────────────────────
    def _setup_fonts(self):
        self.font_title = tkfont.Font(family="Helvetica", size=24, weight="bold")
        self.font_subtitle = tkfont.Font(family="Helvetica", size=11)
        self.font_body = tkfont.Font(family="Helvetica", size=12)
        self.font_small = tkfont.Font(family="Helvetica", size=9)
        self.font_input = tkfont.Font(family="Helvetica", size=13)
        self.font_btn = tkfont.Font(family="Helvetica", size=13, weight="bold")
        self.font_msg = tkfont.Font(family="Helvetica", size=12)
        self.font_time = tkfont.Font(family="Helvetica", size=8)
        self.font_username = tkfont.Font(family="Helvetica", size=10, weight="bold")
        self.font_sidebar_title = tkfont.Font(family="Helvetica", size=11, weight="bold")
        self.font_sidebar = tkfont.Font(family="Helvetica", size=11)
        self.font_badge = tkfont.Font(family="Helvetica", size=9, weight="bold")

    # ═════════════════════════════════════════
    # LOGIN SCREEN
    # ═════════════════════════════════════════
    def _build_login_screen(self):
        self.login_frame = tk.Frame(self.root, bg=BG_DARK)
        self.login_frame.pack(fill="both", expand=True)

        # Center container
        center = tk.Frame(self.login_frame, bg=BG_DARK)
        center.place(relx=0.5, rely=0.5, anchor="center")

        # Logo
        tk.Label(center, text="🌐", font=("Helvetica", 56), bg=BG_DARK,
                 fg=TEXT_LIGHT).pack()
        tk.Label(center, text="SocketChat", font=self.font_title, bg=BG_DARK,
                 fg=TEXT_LIGHT).pack(pady=(4, 0))
        tk.Label(center, text="Group  •  Real-Time  •  Multi-User",
                 font=self.font_small, bg=BG_DARK, fg=TEXT_MUTED).pack(pady=(2, 28))

        # Card
        card = tk.Frame(center, bg=BG_SECONDARY, highlightbackground=BORDER_COLOR,
                        highlightthickness=1)
        card.pack(padx=10)
        inner = tk.Frame(card, bg=BG_SECONDARY)
        inner.pack(padx=30, pady=28)

        # Username
        tk.Label(inner, text="USERNAME", font=self.font_small, bg=BG_SECONDARY,
                 fg=TEXT_MUTED, anchor="w").pack(fill="x")
        self.name_entry = tk.Entry(inner, font=self.font_input, bg=INPUT_BG,
                                   fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                                   relief="flat", width=28)
        self.name_entry.pack(fill="x", ipady=8, pady=(3, 12))
        self.name_entry.focus_set()

        # Host
        tk.Label(inner, text="SERVER IP", font=self.font_small, bg=BG_SECONDARY,
                 fg=TEXT_MUTED, anchor="w").pack(fill="x")
        self.host_entry = tk.Entry(inner, font=self.font_input, bg=INPUT_BG,
                                   fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                                   relief="flat")
        self.host_entry.insert(0, DEFAULT_HOST)
        self.host_entry.pack(fill="x", ipady=8, pady=(3, 12))

        # Port
        tk.Label(inner, text="PORT", font=self.font_small, bg=BG_SECONDARY,
                 fg=TEXT_MUTED, anchor="w").pack(fill="x")
        self.port_entry = tk.Entry(inner, font=self.font_input, bg=INPUT_BG,
                                   fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                                   relief="flat")
        self.port_entry.insert(0, str(DEFAULT_PORT_GROUP))
        self.port_entry.pack(fill="x", ipady=8, pady=(3, 20))

        # Connect button
        self.connect_btn = tk.Button(
            inner, text="⚡  JOIN CHAT", font=self.font_btn,
            bg=ACCENT, fg=TEXT_WHITE, activebackground=ACCENT_HOVER,
            activeforeground=TEXT_WHITE, relief="flat", cursor="hand2",
            command=self._do_connect
        )
        self.connect_btn.pack(fill="x", ipady=12)
        self.name_entry.bind("<Return>", lambda e: self._do_connect())

        # Status
        self.login_status = tk.Label(center, text="", font=self.font_small,
                                     bg=BG_DARK, fg=TEXT_MUTED)
        self.login_status.pack(pady=(14, 0))

    # ═════════════════════════════════════════
    # CHAT SCREEN
    # ═════════════════════════════════════════
    def _build_chat_screen(self):
        self.chat_frame = tk.Frame(self.root, bg=BG_DARK)
        self.chat_frame.pack(fill="both", expand=True)

        # ── Header ──
        header = tk.Frame(self.chat_frame, bg=BG_HEADER, height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        hdr_inner = tk.Frame(header, bg=BG_HEADER)
        hdr_inner.pack(fill="both", expand=True, padx=16)

        tk.Label(hdr_inner, text="🌐", font=("Helvetica", 20), bg=BG_HEADER,
                 fg=TEXT_LIGHT).pack(side="left")
        tk.Label(hdr_inner, text="  Group Chat", font=self.font_body,
                 bg=BG_HEADER, fg=TEXT_LIGHT).pack(side="left")

        # Online badge
        self.online_badge = tk.Label(hdr_inner, text="  0 online  ",
                                      font=self.font_badge, bg=SUCCESS,
                                      fg="#003300")
        self.online_badge.pack(side="right", padx=(0, 4), ipady=2, ipadx=6)

        dot = tk.Canvas(hdr_inner, width=10, height=10, bg=BG_HEADER, highlightthickness=0)
        dot.create_oval(1, 1, 9, 9, fill=SUCCESS, outline="")
        dot.pack(side="right", padx=(0, 4))

        # ── Body: sidebar + messages ──
        body = tk.Frame(self.chat_frame, bg=BG_DARK)
        body.pack(fill="both", expand=True)

        # Sidebar
        self.sidebar = tk.Frame(body, bg=BG_SIDEBAR, width=180)
        self.sidebar.pack(side="right", fill="y")
        self.sidebar.pack_propagate(False)

        sidebar_hdr = tk.Frame(self.sidebar, bg=BG_SIDEBAR)
        sidebar_hdr.pack(fill="x", padx=14, pady=(14, 8))
        tk.Label(sidebar_hdr, text="👥  ONLINE", font=self.font_sidebar_title,
                 bg=BG_SIDEBAR, fg=TEXT_MUTED).pack(anchor="w")

        # Separator
        sep = tk.Frame(self.sidebar, bg=BORDER_COLOR, height=1)
        sep.pack(fill="x", padx=14, pady=(0, 6))

        self.users_frame = tk.Frame(self.sidebar, bg=BG_SIDEBAR)
        self.users_frame.pack(fill="both", expand=True, padx=14)

        # Messages area
        msg_container = tk.Frame(body, bg=BG_DARK)
        msg_container.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(msg_container, bg=BG_DARK, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(msg_container, orient="vertical",
                                      command=self.canvas.yview,
                                      bg=SCROLLBAR_BG, troughcolor=BG_DARK,
                                      activebackground=ACCENT)
        self.msg_inner = tk.Frame(self.canvas, bg=BG_DARK)

        self.msg_inner.bind("<Configure>",
                            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_window = self.canvas.create_window((0, 0), window=self.msg_inner,
                                                        anchor="nw", tags="msg_window")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind_all("<MouseWheel>",
                             lambda e: self.canvas.yview_scroll(-1 * (e.delta // 120), "units"))
        self.canvas.bind_all("<Button-4>",
                             lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>",
                             lambda e: self.canvas.yview_scroll(1, "units"))

        # ── Input bar ──
        input_bar = tk.Frame(self.chat_frame, bg=BG_SECONDARY, height=62)
        input_bar.pack(fill="x", side="bottom")
        input_bar.pack_propagate(False)

        bar_inner = tk.Frame(input_bar, bg=BG_SECONDARY)
        bar_inner.pack(fill="both", expand=True, padx=14, pady=10)

        self.msg_entry = tk.Entry(bar_inner, font=self.font_input, bg=INPUT_BG,
                                  fg=TEXT_LIGHT, insertbackground=TEXT_LIGHT,
                                  relief="flat")
        self.msg_entry.pack(side="left", fill="both", expand=True, ipady=8, padx=(0, 10))
        self.msg_entry.bind("<Return>", lambda e: self._send_message())
        self.msg_entry.focus_set()

        send_btn = tk.Button(bar_inner, text="  ➤  ", font=self.font_btn,
                             bg=ACCENT, fg=TEXT_WHITE, relief="flat",
                             activebackground=ACCENT_HOVER, cursor="hand2",
                             command=self._send_message)
        send_btn.pack(side="right", ipady=6)

        # Welcome
        self._add_system_message(f"Welcome to the group chat, {self.username}! 🎉")

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig("msg_window", width=event.width)

    # ─────────────────────────────────────────
    # Message rendering
    # ─────────────────────────────────────────
    def _add_message(self, username: str, text: str, is_self: bool = False,
                     ts: str = None):
        """Render a chat message bubble."""
        row = tk.Frame(self.msg_inner, bg=BG_DARK)
        row.pack(fill="x", padx=14, pady=3)

        anchor = "e" if is_self else "w"
        bg = ACCENT if is_self else RECV_BUBBLE
        fg = TEXT_WHITE if is_self else TEXT_LIGHT
        name_color = "#c8b8ff" if is_self else username_color(username)

        bubble = tk.Frame(row, bg=bg)
        bubble.pack(anchor=anchor, padx=4)

        # Username
        tk.Label(bubble, text=username if not is_self else "You",
                 font=self.font_username, bg=bg, fg=name_color,
                 anchor="w").pack(fill="x", padx=10, pady=(6, 0))

        # Message
        tk.Label(bubble, text=text, font=self.font_msg, bg=bg, fg=fg,
                 wraplength=350, justify="left", anchor="w").pack(
            fill="x", padx=10, pady=(2, 2))

        # Time
        time_str = ts or datetime.now().strftime("%H:%M")
        tk.Label(bubble, text=time_str, font=self.font_time, bg=bg,
                 fg=TEXT_MUTED, anchor="e").pack(fill="x", padx=10, pady=(0, 6))

        self._scroll_to_bottom()

    def _add_system_message(self, text: str):
        row = tk.Frame(self.msg_inner, bg=BG_DARK)
        row.pack(fill="x", padx=14, pady=6)

        pill = tk.Frame(row, bg=SYSTEM_BG)
        pill.pack()
        tk.Label(pill, text=f"  {text}  ", font=self.font_small,
                 bg=SYSTEM_BG, fg=TEXT_MUTED).pack(padx=12, pady=4)

        self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        self.root.update_idletasks()
        self.canvas.yview_moveto(1.0)

    # ─────────────────────────────────────────
    # Sidebar: online users
    # ─────────────────────────────────────────
    def _update_user_list(self, users: list[str]):
        self.online_users = users
        # Clear sidebar
        for widget in self.users_frame.winfo_children():
            widget.destroy()

        for user in sorted(users):
            row = tk.Frame(self.users_frame, bg=BG_SIDEBAR)
            row.pack(fill="x", pady=2)

            # Dot
            dot = tk.Canvas(row, width=8, height=8, bg=BG_SIDEBAR, highlightthickness=0)
            dot.create_oval(1, 1, 8, 8, fill=ONLINE_DOT, outline="")
            dot.pack(side="left", padx=(0, 6), pady=6)

            color = username_color(user)
            is_you = user == self.username
            display = f"{user} (you)" if is_you else user
            tk.Label(row, text=display, font=self.font_sidebar, bg=BG_SIDEBAR,
                     fg=color, anchor="w").pack(side="left", fill="x")

        # Update badge
        self.online_badge.config(text=f"  {len(users)} online  ")

    # ─────────────────────────────────────────
    # Networking
    # ─────────────────────────────────────────
    def _do_connect(self):
        self.username = self.name_entry.get().strip()
        if not self.username:
            self.login_status.config(text="⚠️  Please enter a username.", fg=ERROR_COLOR)
            return

        host = self.host_entry.get().strip()
        port_str = self.port_entry.get().strip()
        try:
            port = int(port_str)
        except ValueError:
            self.login_status.config(text="⚠️  Invalid port number.", fg=ERROR_COLOR)
            return

        self.login_status.config(text="⏳ Connecting...", fg=ACCENT_2)
        self.connect_btn.config(state="disabled")

        def _thread():
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.connect((host, port))
                send_message(self.sock, {"type": "join", "username": self.username})
                self.connected = True
                self.root.after(0, self._switch_to_chat)
                self._receive_loop()
            except Exception as e:
                self.root.after(0, lambda: self.login_status.config(
                    text=f"❌ {e}", fg=ERROR_COLOR))
                self.root.after(0, lambda: self.connect_btn.config(state="normal"))

        threading.Thread(target=_thread, daemon=True).start()

    def _switch_to_chat(self):
        self.login_frame.destroy()
        self._build_chat_screen()

    def _receive_loop(self):
        while self.connected:
            msg = recv_message(self.sock)
            if msg is None:
                self.root.after(0, lambda: self._add_system_message(
                    "⚠️  Disconnected from server."))
                self.connected = False
                break
            mtype = msg.get("type")
            if mtype == "chat":
                self.root.after(0, lambda m=msg: self._add_message(
                    m["username"], m["text"], is_self=False, ts=m.get("timestamp")))
            elif mtype == "system":
                self.root.after(0, lambda m=msg: self._add_system_message(m["text"]))
            elif mtype == "user_list":
                self.root.after(0, lambda m=msg: self._update_user_list(m["users"]))

    def _send_message(self):
        if not self.connected:
            return
        text = self.msg_entry.get().strip()
        if not text:
            return
        self.msg_entry.delete(0, "end")

        if text.lower() in ("exit", "quit"):
            try:
                send_message(self.sock, {"type": "leave"})
            except OSError:
                pass
            self._add_system_message("👋 You left the chat.")
            self.connected = False
            return

        try:
            send_message(self.sock, {"type": "chat", "text": text})
            self._add_message(self.username, text, is_self=True)
        except (BrokenPipeError, OSError):
            self._add_system_message("⚠️  Failed to send.")

    # ─────────────────────────────────────────
    def _on_close(self):
        self.connected = False
        if self.sock:
            try:
                send_message(self.sock, {"type": "leave"})
            except OSError:
                pass
            try:
                self.sock.close()
            except OSError:
                pass
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = GroupChatGUI()
    app.run()
