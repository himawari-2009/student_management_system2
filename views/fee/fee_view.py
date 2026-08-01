"""
views/fee/fee_view.py
Fee management screen with three tabs matching the project layout:
  - Collect Fee   (create/update a fee record for a student)
  - Fee History   (list all fee records, delete)
  - Pending Fee   (list only Pending/Partial/Overdue records)
"""

import tkinter as tk
from tkinter import ttk

from controllers.fee_controller import FeeController
from dao.student_dao import StudentDAO
from utils.messagebox_util import show_info, show_error, ask_yes_no
from utils.date_util import format_date, today_str
from utils.constants import COLOR_PRIMARY, COLOR_ACCENT, COLOR_BG, COLOR_SUCCESS, COLOR_DANGER, FEE_STATUSES


class FeeView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG)
        self.pack(fill="both", expand=True)

        self.controller = FeeController()
        self.student_dao = StudentDAO()
        self.selected_fee_id = None

        tk.Label(
            self, text="Fee Management", bg=COLOR_BG,
            font=("Segoe UI", 16, "bold"), fg=COLOR_PRIMARY,
        ).pack(anchor="w", padx=25, pady=(20, 10))

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=25, pady=(0, 15))

        self.collect_tab = tk.Frame(self.notebook, bg=COLOR_BG)
        self.history_tab = tk.Frame(self.notebook, bg=COLOR_BG)
        self.pending_tab = tk.Frame(self.notebook, bg=COLOR_BG)

        self.notebook.add(self.collect_tab, text="Collect Fee")
        self.notebook.add(self.history_tab, text="Fee History")
        self.notebook.add(self.pending_tab, text="Pending Fee")

        self._build_collect_tab()
        self._build_history_tab()
        self._build_pending_tab()

        self._refresh_student_dropdown()
        self._load_history()
        self._load_pending()

        self.notebook.bind("<<NotebookTabChanged>>", lambda e: self._on_tab_changed())

    # -------------------------------------------------------- Collect tab
    def _build_collect_tab(self):
        form = tk.LabelFrame(self.collect_tab, text="Collect / Update Fee", bg=COLOR_BG, padx=15, pady=10)
        form.pack(anchor="nw", padx=10, pady=10)

        tk.Label(form, text="Student*", bg=COLOR_BG).grid(row=0, column=0, sticky="w", pady=4)
        self.student_combo = ttk.Combobox(form, state="readonly", width=27)
        self.student_combo.grid(row=0, column=1, pady=4)

        self.amount_due_entry = self._labeled_entry(form, "Amount Due*", 1)
        self.amount_paid_entry = self._labeled_entry(form, "Amount Paid", 2)
        self.due_date_entry = self._labeled_entry(form, "Due Date (YYYY-MM-DD)", 3)
        self.payment_date_entry = self._labeled_entry(form, "Payment Date (YYYY-MM-DD)", 4)

        tk.Label(form, text="Status", bg=COLOR_BG).grid(row=5, column=0, sticky="w", pady=4)
        self.status_combo = ttk.Combobox(form, values=FEE_STATUSES, state="readonly", width=27)
        self.status_combo.grid(row=5, column=1, pady=4)

        self.remarks_entry = self._labeled_entry(form, "Remarks", 6)

        btn_frame = tk.Frame(form, bg=COLOR_BG)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=(15, 0))
        tk.Button(
            btn_frame, text="Collect Fee (New)", command=self._collect_fee,
            bg=COLOR_SUCCESS, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=0, padx=4)
        tk.Button(
            btn_frame, text="Update Selected", command=self._update_fee,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=1, padx=4)
        tk.Button(
            btn_frame, text="Clear Form", command=self._clear_form,
            bg="#7f8c8d", fg="white", relief="flat", padx=10, pady=6,
        ).grid(row=0, column=2, padx=4)

        hint = tk.Label(
            self.collect_tab,
            text="Tip: select a row in 'Fee History' to load it here for updating.",
            bg=COLOR_BG, fg="#7f8c8d", font=("Segoe UI", 9, "italic"),
        )
        hint.pack(anchor="w", padx=10)

    def _labeled_entry(self, parent, label, row):
        tk.Label(parent, text=label, bg=COLOR_BG).grid(row=row, column=0, sticky="w", pady=4)
        entry = ttk.Entry(parent, width=30)
        entry.grid(row=row, column=1, pady=4)
        return entry

    def _refresh_student_dropdown(self):
        students = self.student_dao.get_all_for_dropdown()
        self.student_map = {name: sid for sid, name in students}
        self.student_combo["values"] = list(self.student_map.keys())

    def _collect_fee(self):
        data = self._collect_form()
        new_id, errors = self.controller.add(data)
        if new_id:
            show_info("Success", "Fee record created successfully.")
            self._clear_form()
            self._load_history()
            self._load_pending()
        else:
            show_error("Error", "\n".join(errors) if errors else "Could not create fee record.")

    def _update_fee(self):
        if not self.selected_fee_id:
            show_error("No Selection", "Select a fee record from 'Fee History' first.")
            return
        data = self._collect_form()
        success, errors = self.controller.update(self.selected_fee_id, data)
        if success:
            show_info("Success", "Fee record updated successfully.")
            self._clear_form()
            self._load_history()
            self._load_pending()
        else:
            show_error("Error", "\n".join(errors) if errors else "Could not update fee record.")

    def _collect_form(self):
        student_label = self.student_combo.get()
        return {
            "student_id": self.student_map.get(student_label),
            "amount_due": self.amount_due_entry.get(),
            "amount_paid": self.amount_paid_entry.get() or "0",
            "due_date": self.due_date_entry.get(),
            "payment_date": self.payment_date_entry.get(),
            "status": self.status_combo.get(),
            "remarks": self.remarks_entry.get(),
        }

    def _clear_form(self):
        self.selected_fee_id = None
        self.student_combo.set("")
        for entry in [self.amount_due_entry, self.amount_paid_entry, self.due_date_entry,
                      self.payment_date_entry, self.remarks_entry]:
            entry.delete(0, tk.END)
        self.status_combo.set("")

    # -------------------------------------------------------- History tab
    def _build_history_tab(self):
        top = tk.Frame(self.history_tab, bg=COLOR_BG)
        top.pack(fill="x", padx=10, pady=(10, 5))
        tk.Button(
            top, text="Refresh", command=self._load_history,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=10,
        ).pack(side="left")
        tk.Button(
            top, text="Load Selected into Form", command=self._load_selected_into_form,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=10,
        ).pack(side="left", padx=8)
        tk.Button(
            top, text="Delete Selected", command=self._delete_selected_fee,
            bg=COLOR_DANGER, fg="white", relief="flat", padx=10,
        ).pack(side="left")

        columns = ("id", "student", "due", "paid", "balance", "due_date", "status")
        self.history_tree = ttk.Treeview(self.history_tab, columns=columns, show="headings", height=16)
        for col, label, width in [
            ("id", "ID", 40), ("student", "Student", 150), ("due", "Due", 80),
            ("paid", "Paid", 80), ("balance", "Balance", 80),
            ("due_date", "Due Date", 100), ("status", "Status", 90),
        ]:
            self.history_tree.heading(col, text=label)
            self.history_tree.column(col, width=width)
        self.history_tree.pack(fill="both", expand=True, padx=10, pady=5)

    def _load_history(self):
        fees = self.controller.list_all()
        self.history_tree.delete(*self.history_tree.get_children())
        for f in fees:
            if f is None:
                continue
            self.history_tree.insert(
                "", "end", iid=f.fee_id,
                values=(f.fee_id, f.student_name, f.amount_due, f.amount_paid,
                        f.balance, format_date(f.due_date), f.status),
            )

    def _load_selected_into_form(self):
        selected = self.history_tree.selection()
        if not selected:
            show_error("No Selection", "Select a fee record first.")
            return
        fee_id = int(selected[0])
        fee = self.controller.get(fee_id)
        if not fee:
            return
        self.selected_fee_id = fee.fee_id
        student_label = next((lbl for lbl, sid in self.student_map.items() if sid == fee.student_id), "")
        self.student_combo.set(student_label)
        self.amount_due_entry.delete(0, tk.END)
        self.amount_due_entry.insert(0, str(fee.amount_due))
        self.amount_paid_entry.delete(0, tk.END)
        self.amount_paid_entry.insert(0, str(fee.amount_paid))
        self.due_date_entry.delete(0, tk.END)
        self.due_date_entry.insert(0, format_date(fee.due_date) if fee.due_date else "")
        self.payment_date_entry.delete(0, tk.END)
        self.payment_date_entry.insert(0, format_date(fee.payment_date) if fee.payment_date else "")
        self.status_combo.set(fee.status)
        self.remarks_entry.delete(0, tk.END)
        self.remarks_entry.insert(0, fee.remarks or "")
        self.notebook.select(self.collect_tab)

    def _delete_selected_fee(self):
        selected = self.history_tree.selection()
        if not selected:
            show_error("No Selection", "Select a fee record first.")
            return
        if not ask_yes_no("Confirm Delete", "Delete this fee record permanently?"):
            return
        fee_id = int(selected[0])
        success = self.controller.delete(fee_id)
        if success:
            show_info("Deleted", "Fee record deleted.")
            self._load_history()
            self._load_pending()
        else:
            show_error("Error", "Could not delete fee record.")

    # -------------------------------------------------------- Pending tab
    def _build_pending_tab(self):
        top = tk.Frame(self.pending_tab, bg=COLOR_BG)
        top.pack(fill="x", padx=10, pady=(10, 5))
        tk.Button(
            top, text="Refresh", command=self._load_pending,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=10,
        ).pack(side="left")

        columns = ("id", "student", "due", "paid", "balance", "due_date", "status")
        self.pending_tree = ttk.Treeview(self.pending_tab, columns=columns, show="headings", height=16)
        for col, label, width in [
            ("id", "ID", 40), ("student", "Student", 150), ("due", "Due", 80),
            ("paid", "Paid", 80), ("balance", "Balance", 80),
            ("due_date", "Due Date", 100), ("status", "Status", 90),
        ]:
            self.pending_tree.heading(col, text=label)
            self.pending_tree.column(col, width=width)
        self.pending_tree.pack(fill="both", expand=True, padx=10, pady=5)

    def _load_pending(self):
        fees = self.controller.list_pending()
        self.pending_tree.delete(*self.pending_tree.get_children())
        for f in fees:
            if f is None:
                continue
            self.pending_tree.insert(
                "", "end", iid=f.fee_id,
                values=(f.fee_id, f.student_name, f.amount_due, f.amount_paid,
                        f.balance, format_date(f.due_date), f.status),
            )

    def _on_tab_changed(self):
        current = self.notebook.index(self.notebook.select())
        if current == 1:
            self._load_history()
        elif current == 2:
            self._load_pending()
