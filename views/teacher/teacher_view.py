"""
views/teacher/teacher_view.py
Teacher management screen: add, update, delete, list (and search).
"""

import tkinter as tk
from tkinter import ttk

from controllers.teacher_controller import TeacherController
from utils.messagebox_util import show_info, show_error, ask_yes_no
from utils.constants import COLOR_PRIMARY, COLOR_ACCENT, COLOR_BG, COLOR_SUCCESS, COLOR_DANGER


class TeacherView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG)
        self.pack(fill="both", expand=True)

        self.controller = TeacherController()
        self.selected_teacher_id = None

        self._build_ui()
        self._load_list()

    def _build_ui(self):
        tk.Label(
            self, text="Teacher Management", bg=COLOR_BG,
            font=("Segoe UI", 16, "bold"), fg=COLOR_PRIMARY,
        ).pack(anchor="w", padx=25, pady=(20, 10))

        body = tk.Frame(self, bg=COLOR_BG)
        body.pack(fill="both", expand=True, padx=25)

        form = tk.LabelFrame(body, text="Teacher Details", bg=COLOR_BG, padx=15, pady=10)
        form.pack(side="left", fill="y", padx=(0, 15))

        self.first_name_entry = self._labeled_entry(form, "First Name*", 0)
        self.last_name_entry = self._labeled_entry(form, "Last Name*", 1)
        self.email_entry = self._labeled_entry(form, "Email", 2)
        self.phone_entry = self._labeled_entry(form, "Phone", 3)
        self.subject_entry = self._labeled_entry(form, "Subject", 4)

        btn_frame = tk.Frame(form, bg=COLOR_BG)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=(15, 0))
        tk.Button(
            btn_frame, text="Add Teacher", command=self._add_teacher,
            bg=COLOR_SUCCESS, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=0, padx=4)
        tk.Button(
            btn_frame, text="Update Selected", command=self._update_teacher,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=1, padx=4)
        tk.Button(
            btn_frame, text="Delete Selected", command=self._delete_teacher,
            bg=COLOR_DANGER, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=2, padx=4)
        tk.Button(
            btn_frame, text="Clear Form", command=self._clear_form,
            bg="#7f8c8d", fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=1, column=0, columnspan=3, pady=(6, 0), sticky="ew")

        right = tk.Frame(body, bg=COLOR_BG)
        right.pack(side="left", fill="both", expand=True)

        search_frame = tk.Frame(right, bg=COLOR_BG)
        search_frame.pack(fill="x", pady=(0, 8))
        tk.Label(search_frame, text="Search:", bg=COLOR_BG).pack(side="left")
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=8)
        self.search_entry.bind("<KeyRelease>", lambda e: self._load_list())
        tk.Button(
            search_frame, text="Refresh", command=self._load_list,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=10,
        ).pack(side="left")

        columns = ("id", "name", "email", "phone", "subject")
        self.tree = ttk.Treeview(right, columns=columns, show="headings", height=18)
        for col, label, width in [
            ("id", "ID", 40), ("name", "Name", 160), ("email", "Email", 170),
            ("phone", "Phone", 110), ("subject", "Subject", 140),
        ]:
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width)
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select_row)

        scrollbar = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="left", fill="y")

    def _labeled_entry(self, parent, label, row):
        tk.Label(parent, text=label, bg=COLOR_BG).grid(row=row, column=0, sticky="w", pady=4)
        entry = ttk.Entry(parent, width=30)
        entry.grid(row=row, column=1, pady=4)
        return entry

    def _load_list(self):
        keyword = self.search_entry.get().strip()
        teachers = self.controller.search(keyword)
        self.tree.delete(*self.tree.get_children())
        for t in teachers:
            if t is None:
                continue
            self.tree.insert(
                "", "end", iid=t.teacher_id,
                values=(t.teacher_id, t.full_name, t.email or "", t.phone or "",
                        t.subject or ""),
            )

    def _on_select_row(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        teacher_id = int(selected[0])
        teacher = self.controller.get(teacher_id)
        if not teacher:
            return
        self.selected_teacher_id = teacher.teacher_id
        self.first_name_entry.delete(0, tk.END)
        self.first_name_entry.insert(0, teacher.first_name)
        self.last_name_entry.delete(0, tk.END)
        self.last_name_entry.insert(0, teacher.last_name)
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, teacher.email or "")
        self.phone_entry.delete(0, tk.END)
        self.phone_entry.insert(0, teacher.phone or "")
        self.subject_entry.delete(0, tk.END)
        self.subject_entry.insert(0, teacher.subject or "")

    def _collect_form(self):
        return {
            "first_name": self.first_name_entry.get(),
            "last_name": self.last_name_entry.get(),
            "email": self.email_entry.get(),
            "phone": self.phone_entry.get(),
            "subject": self.subject_entry.get(),
        }

    def _add_teacher(self):
        data = self._collect_form()
        new_id, errors = self.controller.add(data)
        if new_id:
            show_info("Success", "Teacher added successfully.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "\n".join(errors) if errors else "Could not add teacher.")

    def _update_teacher(self):
        if not self.selected_teacher_id:
            show_error("No Selection", "Select a teacher from the list first.")
            return
        data = self._collect_form()
        success, errors = self.controller.update(self.selected_teacher_id, data)
        if success:
            show_info("Success", "Teacher updated successfully.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "\n".join(errors) if errors else "Could not update teacher.")

    def _delete_teacher(self):
        if not self.selected_teacher_id:
            show_error("No Selection", "Select a teacher from the list first.")
            return
        if not ask_yes_no("Confirm Delete", "Delete this teacher permanently?"):
            return
        success = self.controller.delete(self.selected_teacher_id)
        if success:
            show_info("Deleted", "Teacher deleted.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "Could not delete teacher.")

    def _clear_form(self):
        self.selected_teacher_id = None
        for entry in [self.first_name_entry, self.last_name_entry, self.email_entry,
                      self.phone_entry, self.subject_entry]:
            entry.delete(0, tk.END)
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())
