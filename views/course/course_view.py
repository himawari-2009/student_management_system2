"""
views/course/course_view.py
Course management screen: add, update, delete, list (and search).
"""

import tkinter as tk
from tkinter import ttk

from controllers.course_controller import CourseController
from dao.teacher_dao import TeacherDAO
from utils.messagebox_util import show_info, show_error, ask_yes_no
from utils.constants import COLOR_PRIMARY, COLOR_ACCENT, COLOR_BG, COLOR_SUCCESS, COLOR_DANGER


class CourseView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG)
        self.pack(fill="both", expand=True)

        self.controller = CourseController()
        self.teacher_dao = TeacherDAO()
        self.selected_course_id = None

        self._build_ui()
        self._refresh_teacher_dropdown()
        self._load_list()

    def _build_ui(self):
        tk.Label(
            self, text="Course Management", bg=COLOR_BG,
            font=("Segoe UI", 16, "bold"), fg=COLOR_PRIMARY,
        ).pack(anchor="w", padx=25, pady=(20, 10))

        body = tk.Frame(self, bg=COLOR_BG)
        body.pack(fill="both", expand=True, padx=25)

        form = tk.LabelFrame(body, text="Course Details", bg=COLOR_BG, padx=15, pady=10)
        form.pack(side="left", fill="y", padx=(0, 15))

        self.code_entry = self._labeled_entry(form, "Course Code*", 0)
        self.name_entry = self._labeled_entry(form, "Course Name*", 1)
        self.credits_entry = self._labeled_entry(form, "Credits*", 2)

        tk.Label(form, text="Teacher", bg=COLOR_BG).grid(row=3, column=0, sticky="w", pady=4)
        self.teacher_combo = ttk.Combobox(form, state="readonly", width=27)
        self.teacher_combo.grid(row=3, column=1, pady=4)

        btn_frame = tk.Frame(form, bg=COLOR_BG)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=(15, 0))
        tk.Button(
            btn_frame, text="Add Course", command=self._add_course,
            bg=COLOR_SUCCESS, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=0, padx=4)
        tk.Button(
            btn_frame, text="Update Selected", command=self._update_course,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=1, padx=4)
        tk.Button(
            btn_frame, text="Delete Selected", command=self._delete_course,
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

        columns = ("id", "code", "name", "credits", "teacher")
        self.tree = ttk.Treeview(right, columns=columns, show="headings", height=18)
        for col, label, width in [
            ("id", "ID", 40), ("code", "Code", 90), ("name", "Name", 200),
            ("credits", "Credits", 70), ("teacher", "Teacher", 160),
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

    def _refresh_teacher_dropdown(self):
        teachers = self.teacher_dao.get_all_for_dropdown()
        self.teacher_map = {name: tid for tid, name in teachers}
        self.teacher_combo["values"] = list(self.teacher_map.keys())

    def _load_list(self):
        keyword = self.search_entry.get().strip()
        courses = self.controller.search(keyword)
        self.tree.delete(*self.tree.get_children())
        for c in courses:
            if c is None:
                continue
            self.tree.insert(
                "", "end", iid=c.course_id,
                values=(c.course_id, c.course_code, c.course_name, c.credits,
                        c.teacher_name or "-"),
            )

    def _on_select_row(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        course_id = int(selected[0])
        course = self.controller.get(course_id)
        if not course:
            return
        self.selected_course_id = course.course_id
        self.code_entry.delete(0, tk.END)
        self.code_entry.insert(0, course.course_code)
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, course.course_name)
        self.credits_entry.delete(0, tk.END)
        self.credits_entry.insert(0, str(course.credits))
        teacher_label = next((lbl for lbl, tid in self.teacher_map.items() if tid == course.teacher_id), "")
        self.teacher_combo.set(teacher_label)

    def _collect_form(self):
        teacher_label = self.teacher_combo.get()
        return {
            "course_code": self.code_entry.get(),
            "course_name": self.name_entry.get(),
            "credits": self.credits_entry.get() or "3",
            "teacher_id": self.teacher_map.get(teacher_label),
        }

    def _add_course(self):
        data = self._collect_form()
        new_id, errors = self.controller.add(data)
        if new_id:
            show_info("Success", "Course added successfully.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "\n".join(errors) if errors else "Could not add course.")

    def _update_course(self):
        if not self.selected_course_id:
            show_error("No Selection", "Select a course from the list first.")
            return
        data = self._collect_form()
        success, errors = self.controller.update(self.selected_course_id, data)
        if success:
            show_info("Success", "Course updated successfully.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "\n".join(errors) if errors else "Could not update course.")

    def _delete_course(self):
        if not self.selected_course_id:
            show_error("No Selection", "Select a course from the list first.")
            return
        if not ask_yes_no("Confirm Delete", "Delete this course permanently?"):
            return
        success = self.controller.delete(self.selected_course_id)
        if success:
            show_info("Deleted", "Course deleted.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "Could not delete course.")

    def _clear_form(self):
        self.selected_course_id = None
        for entry in [self.code_entry, self.name_entry, self.credits_entry]:
            entry.delete(0, tk.END)
        self.teacher_combo.set("")
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())
