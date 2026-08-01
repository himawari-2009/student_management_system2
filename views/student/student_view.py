"""
views/student/student_view.py
Student management screen: covers add, update, delete, search, and list
(as called out in the project layout under views/student/).
"""

import tkinter as tk
from tkinter import ttk

from controllers.student_controller import StudentController
from controllers.course_controller import CourseController
from utils.messagebox_util import show_info, show_error, ask_yes_no
from utils.date_util import format_date
from utils.constants import COLOR_PRIMARY, COLOR_ACCENT, COLOR_BG, COLOR_SUCCESS, COLOR_DANGER, GENDERS


class StudentView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG)
        self.pack(fill="both", expand=True)

        self.controller = StudentController()
        self.course_controller = CourseController()
        self.selected_student_id = None

        self._build_ui()
        self._refresh_course_dropdown()
        self._load_list()

    # ------------------------------------------------------------ layout
    def _build_ui(self):
        tk.Label(
            self, text="Student Management", bg=COLOR_BG,
            font=("Segoe UI", 16, "bold"), fg=COLOR_PRIMARY,
        ).pack(anchor="w", padx=25, pady=(20, 10))

        body = tk.Frame(self, bg=COLOR_BG)
        body.pack(fill="both", expand=True, padx=25)

        # ---- Left: form (Add / Update) ----
        form = tk.LabelFrame(body, text="Student Details", bg=COLOR_BG, padx=15, pady=10)
        form.pack(side="left", fill="y", padx=(0, 15))

        self.first_name_entry = self._labeled_entry(form, "First Name*", 0)
        self.last_name_entry = self._labeled_entry(form, "Last Name*", 1)
        self.email_entry = self._labeled_entry(form, "Email", 2)
        self.phone_entry = self._labeled_entry(form, "Phone", 3)
        self.dob_entry = self._labeled_entry(form, "Date of Birth (YYYY-MM-DD)", 4)

        tk.Label(form, text="Gender", bg=COLOR_BG).grid(row=5, column=0, sticky="w", pady=4)
        self.gender_combo = ttk.Combobox(form, values=GENDERS, state="readonly", width=27)
        self.gender_combo.set(GENDERS[0])
        self.gender_combo.grid(row=5, column=1, pady=4)

        tk.Label(form, text="Address", bg=COLOR_BG).grid(row=6, column=0, sticky="w", pady=4)
        self.address_entry = ttk.Entry(form, width=30)
        self.address_entry.grid(row=6, column=1, pady=4)

        tk.Label(form, text="Course", bg=COLOR_BG).grid(row=7, column=0, sticky="w", pady=4)
        self.course_combo = ttk.Combobox(form, state="readonly", width=27)
        self.course_combo.grid(row=7, column=1, pady=4)

        btn_frame = tk.Frame(form, bg=COLOR_BG)
        btn_frame.grid(row=8, column=0, columnspan=2, pady=(15, 0))

        tk.Button(
            btn_frame, text="Add Student", command=self._add_student,
            bg=COLOR_SUCCESS, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=0, padx=4)
        tk.Button(
            btn_frame, text="Update Selected", command=self._update_student,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=1, padx=4)
        tk.Button(
            btn_frame, text="Delete Selected", command=self._delete_student,
            bg=COLOR_DANGER, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=2, padx=4)
        tk.Button(
            btn_frame, text="Clear Form", command=self._clear_form,
            bg="#7f8c8d", fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=1, column=0, columnspan=3, pady=(6, 0), sticky="ew")

        # ---- Right: search + list ----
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

        columns = ("id", "name", "email", "phone", "course", "gender", "enrolled")
        self.tree = ttk.Treeview(right, columns=columns, show="headings", height=18)
        headers = [
            ("id", "ID", 40), ("name", "Name", 150), ("email", "Email", 160),
            ("phone", "Phone", 100), ("course", "Course", 130),
            ("gender", "Gender", 70), ("enrolled", "Enrolled", 90),
        ]
        for col, label, width in headers:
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

    # ------------------------------------------------------------- data
    def _refresh_course_dropdown(self):
        courses = self.course_controller.dao.get_all_for_dropdown()
        self.course_map = {label: cid for cid, label in courses}
        self.course_combo["values"] = list(self.course_map.keys())

    def _load_list(self):
        keyword = self.search_entry.get().strip()
        students = self.controller.search(keyword)
        self.tree.delete(*self.tree.get_children())
        for s in students:
            if s is None:
                continue
            self.tree.insert(
                "", "end", iid=s.student_id,
                values=(s.student_id, s.full_name, s.email or "", s.phone or "",
                        s.course_name or "-", s.gender or "", format_date(s.enrolled_on)),
            )

    def _on_select_row(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        student_id = int(selected[0])
        student = self.controller.get(student_id)
        if not student:
            return
        self.selected_student_id = student.student_id
        self.first_name_entry.delete(0, tk.END)
        self.first_name_entry.insert(0, student.first_name)
        self.last_name_entry.delete(0, tk.END)
        self.last_name_entry.insert(0, student.last_name)
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, student.email or "")
        self.phone_entry.delete(0, tk.END)
        self.phone_entry.insert(0, student.phone or "")
        self.dob_entry.delete(0, tk.END)
        self.dob_entry.insert(0, format_date(student.date_of_birth) if student.date_of_birth else "")
        self.gender_combo.set(student.gender or GENDERS[0])
        self.address_entry.delete(0, tk.END)
        self.address_entry.insert(0, student.address or "")

        course_label = next((lbl for lbl, cid in self.course_map.items() if cid == student.course_id), "")
        self.course_combo.set(course_label)

    def _collect_form(self):
        course_label = self.course_combo.get()
        return {
            "first_name": self.first_name_entry.get(),
            "last_name": self.last_name_entry.get(),
            "email": self.email_entry.get(),
            "phone": self.phone_entry.get(),
            "date_of_birth": self.dob_entry.get(),
            "gender": self.gender_combo.get(),
            "address": self.address_entry.get(),
            "course_id": self.course_map.get(course_label),
        }

    def _add_student(self):
        data = self._collect_form()
        new_id, errors = self.controller.add(data)
        if new_id:
            show_info("Success", "Student added successfully.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "\n".join(errors) if errors else "Could not add student.")

    def _update_student(self):
        if not self.selected_student_id:
            show_error("No Selection", "Select a student from the list first.")
            return
        data = self._collect_form()
        success, errors = self.controller.update(self.selected_student_id, data)
        if success:
            show_info("Success", "Student updated successfully.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "\n".join(errors) if errors else "Could not update student.")

    def _delete_student(self):
        if not self.selected_student_id:
            show_error("No Selection", "Select a student from the list first.")
            return
        if not ask_yes_no("Confirm Delete", "Delete this student permanently?"):
            return
        success = self.controller.delete(self.selected_student_id)
        if success:
            show_info("Deleted", "Student deleted.")
            self._clear_form()
            self._load_list()
        else:
            show_error("Error", "Could not delete student.")

    def _clear_form(self):
        self.selected_student_id = None
        for entry in [self.first_name_entry, self.last_name_entry, self.email_entry,
                      self.phone_entry, self.dob_entry, self.address_entry]:
            entry.delete(0, tk.END)
        self.gender_combo.set(GENDERS[0])
        self.course_combo.set("")
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())
