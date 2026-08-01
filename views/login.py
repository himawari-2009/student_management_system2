"""
views/login.py
Login screen.

CRITICAL: the username/password entered here are NEVER compared against
config.py. They go through LoginController -> AuthService -> UserDAO,
which runs a live SQL query against the `users` table in MySQL. Only a
correct row in that table (matching username + SHA-256 password hash)
lets you in.
"""

import tkinter as tk
from tkinter import ttk

from config import APP_NAME, LOGIN_WINDOW_SIZE
from controllers.login_controller import LoginController
from utils.messagebox_util import show_error
from utils.constants import COLOR_PRIMARY, COLOR_ACCENT, COLOR_BG


class LoginView(tk.Tk):
    def __init__(self, on_login_success):
        super().__init__()
        self.title(f"{APP_NAME} - Login")
        self.geometry(LOGIN_WINDOW_SIZE)
        self.resizable(False, False)
        self.configure(bg=COLOR_BG)

        self.on_login_success = on_login_success
        self.controller = LoginController()

        self._build_ui()
        self.bind("<Return>", lambda event: self._attempt_login())
        self.username_entry.focus_set()

    def _build_ui(self):
        header = tk.Frame(self, bg=COLOR_PRIMARY, height=110)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="🎓", font=("Segoe UI", 30), bg=COLOR_PRIMARY, fg="white"
        ).pack(pady=(14, 0))
        tk.Label(
            header, text=APP_NAME, font=("Segoe UI", 15, "bold"),
            bg=COLOR_PRIMARY, fg="white"
        ).pack()

        form = tk.Frame(self, bg=COLOR_BG)
        form.pack(expand=True, fill="both", padx=40, pady=30)

        tk.Label(form, text="Username", bg=COLOR_BG, font=("Segoe UI", 10)).pack(
            anchor="w"
        )
        self.username_entry = ttk.Entry(form, font=("Segoe UI", 11))
        self.username_entry.pack(fill="x", pady=(2, 15))

        tk.Label(form, text="Password", bg=COLOR_BG, font=("Segoe UI", 10)).pack(
            anchor="w"
        )
        self.password_entry = ttk.Entry(form, font=("Segoe UI", 11), show="●")
        self.password_entry.pack(fill="x", pady=(2, 20))

        login_btn = tk.Button(
            form, text="LOG IN", command=self._attempt_login,
            bg=COLOR_ACCENT, fg="white", font=("Segoe UI", 11, "bold"),
            relief="flat", cursor="hand2", activebackground="#1f618d",
            activeforeground="white", height=2,
        )
        login_btn.pack(fill="x")

        self.status_label = tk.Label(
            form, text="", bg=COLOR_BG, fg="#c0392b", font=("Segoe UI", 9)
        )
        self.status_label.pack(pady=(12, 0))

        hint = tk.Label(
            form,
            text="Credentials are verified against the MySQL 'users' table.",
            bg=COLOR_BG, fg="#7f8c8d", font=("Segoe UI", 8, "italic"),
        )
        hint.pack(side="bottom", pady=(20, 0))

    def _attempt_login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        self.status_label.config(text="")

        user, errors = self.controller.login(username, password)
        if user is None:
            message = " ".join(errors) if errors else "Invalid username or password."
            self.status_label.config(text=message)
            show_error("Login Failed", message)
            self.password_entry.delete(0, tk.END)
            return

        self.destroy()
        self.on_login_success(user)


def launch_login(on_login_success):
    app = LoginView(on_login_success)
    app.mainloop()
