"""
views/manage_users_view.py
Admin-only screen to manage application LOGIN accounts stored in the
`users` table (the same table the login screen authenticates against).
"""

import tkinter as tk
from tkinter import ttk

from dao.user_dao import UserDAO
from services.auth_service import AuthService
from utils.messagebox_util import show_info, show_error, ask_yes_no
from utils.constants import COLOR_PRIMARY, COLOR_ACCENT, COLOR_BG, USER_ROLES


class ManageUsersView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG)
        self.pack(fill="both", expand=True)

        self.user_dao = UserDAO()
        self.auth_service = AuthService()

        self._build_ui()
        self._load_users()

    def _build_ui(self):
        tk.Label(
            self, text="Manage Login Users", bg=COLOR_BG,
            font=("Segoe UI", 16, "bold"), fg=COLOR_PRIMARY,
        ).pack(anchor="w", padx=25, pady=(20, 10))

        form = tk.LabelFrame(self, text="Add New Login User", bg=COLOR_BG, padx=15, pady=10)
        form.pack(fill="x", padx=25, pady=5)

        tk.Label(form, text="Username:", bg=COLOR_BG).grid(row=0, column=0, sticky="w", pady=4)
        self.username_entry = ttk.Entry(form, width=20)
        self.username_entry.grid(row=0, column=1, padx=8)

        tk.Label(form, text="Password:", bg=COLOR_BG).grid(row=0, column=2, sticky="w", pady=4)
        self.password_entry = ttk.Entry(form, width=20, show="●")
        self.password_entry.grid(row=0, column=3, padx=8)

        tk.Label(form, text="Full Name:", bg=COLOR_BG).grid(row=1, column=0, sticky="w", pady=4)
        self.fullname_entry = ttk.Entry(form, width=20)
        self.fullname_entry.grid(row=1, column=1, padx=8)

        tk.Label(form, text="Role:", bg=COLOR_BG).grid(row=1, column=2, sticky="w", pady=4)
        self.role_combo = ttk.Combobox(form, values=USER_ROLES, width=17, state="readonly")
        self.role_combo.set(USER_ROLES[-1])
        self.role_combo.grid(row=1, column=3, padx=8)

        tk.Button(
            form, text="Create User", command=self._create_user,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=15, pady=5,
        ).grid(row=0, column=4, rowspan=2, padx=15)

        # table
        table_frame = tk.Frame(self, bg=COLOR_BG)
        table_frame.pack(fill="both", expand=True, padx=25, pady=15)

        columns = ("username", "full_name", "role", "is_active")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=14)
        for col, label, width in [
            ("username", "Username", 150), ("full_name", "Full Name", 220),
            ("role", "Role", 100), ("is_active", "Active", 80),
        ]:
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width)
        self.tree.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        btn_frame = tk.Frame(self, bg=COLOR_BG)
        btn_frame.pack(fill="x", padx=25, pady=(0, 15))
        tk.Button(
            btn_frame, text="Deactivate Selected", command=self._deactivate_selected,
            bg="#c0392b", fg="white", relief="flat", padx=12, pady=5,
        ).pack(side="left")
        tk.Button(
            btn_frame, text="Refresh", command=self._load_users,
            bg="#7f8c8d", fg="white", relief="flat", padx=12, pady=5,
        ).pack(side="left", padx=10)

    def _load_users(self):
        self.tree.delete(*self.tree.get_children())
        for u in self.user_dao.get_all():
            if u is None:
                continue
            self.tree.insert(
                "", "end", iid=u.username,
                values=(u.username, u.full_name, u.role, "Yes" if u.is_active else "No"),
            )

    def _create_user(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        full_name = self.fullname_entry.get().strip()
        role = self.role_combo.get()

        if not username or not password or not full_name:
            show_error("Validation Error", "Username, password, and full name are required.")
            return

        try:
            self.auth_service.register_user(username, password, full_name, role)
            show_info("Success", f"User '{username}' created successfully.")
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            self.fullname_entry.delete(0, tk.END)
            self._load_users()
        except ValueError as e:
            show_error("Error", str(e))
        except Exception as e:
            show_error("Database Error", str(e))

    def _deactivate_selected(self):
        selected = self.tree.selection()
        if not selected:
            show_error("No Selection", "Please select a user to deactivate.")
            return
        username = selected[0]
        if not ask_yes_no("Confirm", f"Deactivate login access for '{username}'?"):
            return
        self.user_dao.deactivate_user(username)
        self._load_users()
