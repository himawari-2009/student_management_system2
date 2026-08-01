"""
views/dashboard.py
Main application window shown after a successful DB-authenticated login.
Provides navigation to Students, Courses, Teachers, Fees, Reports, and
(for admins) User Management.
"""

import tkinter as tk
from tkinter import ttk

from config import APP_NAME, MAIN_WINDOW_SIZE
from controllers.dashboard_controller import DashboardController
from utils.constants import COLOR_PRIMARY, COLOR_ACCENT, COLOR_BG, COLOR_SUCCESS, COLOR_DANGER

from views.student.student_view import StudentView
from views.course.course_view import CourseView
from views.teacher.teacher_view import TeacherView
from views.fee.fee_view import FeeView
from views.reports.reports_view import ReportsView
from views.manage_users_view import ManageUsersView


class DashboardView(tk.Tk):
    def __init__(self, current_user, on_logout):
        super().__init__()
        self.current_user = current_user
        self.on_logout = on_logout

        self.title(f"{APP_NAME} - Dashboard")
        self.geometry(MAIN_WINDOW_SIZE)
        self.minsize(950, 600)
        self.configure(bg=COLOR_BG)

        self.controller = DashboardController()

        self._build_sidebar()
        self._build_content_area()
        self.show_home()

    # ------------------------------------------------------------ layout
    def _build_sidebar(self):
        sidebar = tk.Frame(self, bg=COLOR_PRIMARY, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="🎓 " + APP_NAME, bg=COLOR_PRIMARY, fg="white",
            font=("Segoe UI", 11, "bold"), wraplength=190, justify="left",
        ).pack(pady=(20, 10), padx=15, anchor="w")

        tk.Label(
            sidebar, text=f"Logged in as:\n{self.current_user.full_name} ({self.current_user.role})",
            bg=COLOR_PRIMARY, fg="#bdc3c7", font=("Segoe UI", 9), justify="left",
        ).pack(pady=(0, 20), padx=15, anchor="w")

        nav_items = [
            ("🏠  Home", self.show_home),
            ("👨‍🎓  Students", self.show_students),
            ("📚  Courses", self.show_courses),
            ("👩‍🏫  Teachers", self.show_teachers),
            ("💵  Fees", self.show_fees),
            ("📊  Reports", self.show_reports),
        ]
        if self.current_user.role == "admin":
            nav_items.append(("🔑  Manage Users", self.show_manage_users))

        for label, command in nav_items:
            btn = tk.Button(
                sidebar, text=label, command=command, anchor="w",
                bg=COLOR_PRIMARY, fg="white", relief="flat",
                font=("Segoe UI", 10), activebackground=COLOR_ACCENT,
                activeforeground="white", cursor="hand2", padx=15, pady=10,
            )
            btn.pack(fill="x")

        tk.Frame(sidebar, bg=COLOR_PRIMARY).pack(expand=True, fill="both")

        logout_btn = tk.Button(
            sidebar, text="🚪  Logout", command=self._logout, anchor="w",
            bg=COLOR_DANGER, fg="white", relief="flat",
            font=("Segoe UI", 10, "bold"), cursor="hand2", padx=15, pady=10,
        )
        logout_btn.pack(fill="x", side="bottom")

    def _build_content_area(self):
        self.content = tk.Frame(self, bg=COLOR_BG)
        self.content.pack(side="right", fill="both", expand=True)

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    # -------------------------------------------------------------- pages
    def show_home(self):
        self._clear_content()
        summary = self.controller.get_summary()

        tk.Label(
            self.content, text="Dashboard Overview", bg=COLOR_BG,
            font=("Segoe UI", 18, "bold"), fg=COLOR_PRIMARY,
        ).pack(anchor="w", padx=30, pady=(25, 15))

        cards_frame = tk.Frame(self.content, bg=COLOR_BG)
        cards_frame.pack(fill="x", padx=30)

        cards = [
            ("Total Students", summary["total_students"], COLOR_ACCENT),
            ("Total Courses", summary["total_courses"], COLOR_SUCCESS),
            ("Fees Collected", f"₹{summary['total_collected']}", "#8e44ad"),
            ("Fees Pending", f"₹{summary['total_pending']}", COLOR_DANGER),
        ]
        for i, (label, value, color) in enumerate(cards):
            card = tk.Frame(cards_frame, bg=color, width=220, height=110)
            card.grid(row=0, column=i, padx=10, pady=5, sticky="nsew")
            card.grid_propagate(False)
            cards_frame.grid_columnconfigure(i, weight=1)
            tk.Label(
                card, text=str(value), bg=color, fg="white",
                font=("Segoe UI", 20, "bold"),
            ).pack(pady=(18, 0))
            tk.Label(
                card, text=label, bg=color, fg="white", font=("Segoe UI", 10)
            ).pack()

        tk.Label(
            self.content,
            text="Use the sidebar to manage students, courses, teachers and fees.",
            bg=COLOR_BG, fg="#7f8c8d", font=("Segoe UI", 10),
        ).pack(anchor="w", padx=30, pady=30)

    def show_students(self):
        self._clear_content()
        StudentView(self.content)

    def show_courses(self):
        self._clear_content()
        CourseView(self.content)

    def show_teachers(self):
        self._clear_content()
        TeacherView(self.content)

    def show_fees(self):
        self._clear_content()
        FeeView(self.content)

    def show_reports(self):
        self._clear_content()
        ReportsView(self.content)

    def show_manage_users(self):
        self._clear_content()
        ManageUsersView(self.content)

    # ------------------------------------------------------------- logout
    def _logout(self):
        self.destroy()
        self.on_logout()


def launch_dashboard(current_user, on_logout):
    app = DashboardView(current_user, on_logout)
    app.mainloop()
