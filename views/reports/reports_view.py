"""
views/reports/reports_view.py
Reports screen: student report, fee report, pending-fee report.
Each report renders in a table and can be exported to CSV under reports/.
"""

import tkinter as tk
from tkinter import ttk

from services.report_service import ReportService
from utils.messagebox_util import show_info, show_error
from utils.constants import COLOR_PRIMARY, COLOR_ACCENT, COLOR_BG, COLOR_SUCCESS


class ReportsView(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLOR_BG)
        self.pack(fill="both", expand=True)

        self.report_service = ReportService()

        tk.Label(
            self, text="Reports", bg=COLOR_BG,
            font=("Segoe UI", 16, "bold"), fg=COLOR_PRIMARY,
        ).pack(anchor="w", padx=25, pady=(20, 10))

        btn_frame = tk.Frame(self, bg=COLOR_BG)
        btn_frame.pack(fill="x", padx=25)

        tk.Button(
            btn_frame, text="Student Report", command=self._show_student_report,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=12, pady=6,
        ).pack(side="left", padx=(0, 8))
        tk.Button(
            btn_frame, text="Fee Report", command=self._show_fee_report,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=12, pady=6,
        ).pack(side="left", padx=8)
        tk.Button(
            btn_frame, text="Pending Fee Report", command=self._show_pending_fee_report,
            bg=COLOR_ACCENT, fg="white", relief="flat", padx=12, pady=6,
        ).pack(side="left", padx=8)

        self.export_btn = tk.Button(
            btn_frame, text="Export Current View to CSV", command=self._export_current,
            bg=COLOR_SUCCESS, fg="white", relief="flat", padx=12, pady=6,
        )
        self.export_btn.pack(side="right")

        table_frame = tk.Frame(self, bg=COLOR_BG)
        table_frame.pack(fill="both", expand=True, padx=25, pady=15)

        self.tree = ttk.Treeview(table_frame, show="headings", height=20)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.current_report = None  # 'student' | 'fee' | 'pending'
        self._show_student_report()

    def _populate_tree(self, headers, rows):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = headers
        for h in headers:
            self.tree.heading(h, text=h)
            self.tree.column(h, width=max(80, int(900 / len(headers))))
        for row in rows:
            self.tree.insert("", "end", values=row)

    def _show_student_report(self):
        headers, rows = self.report_service.student_report_rows()
        self._populate_tree(headers, rows)
        self.current_report = "student"

    def _show_fee_report(self):
        headers, rows = self.report_service.fee_report_rows()
        self._populate_tree(headers, rows)
        self.current_report = "fee"

    def _show_pending_fee_report(self):
        headers, rows = self.report_service.pending_fee_report_rows()
        self._populate_tree(headers, rows)
        self.current_report = "pending"

    def _export_current(self):
        try:
            if self.current_report == "student":
                path = self.report_service.export_student_report()
            elif self.current_report == "fee":
                path = self.report_service.export_fee_report()
            elif self.current_report == "pending":
                path = self.report_service.export_pending_fee_report()
            else:
                show_error("Error", "No report selected.")
                return
            show_info("Export Complete", f"Report exported to:\n{path}")
        except Exception as e:
            show_error("Export Failed", str(e))
