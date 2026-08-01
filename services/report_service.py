"""services/report_service.py - builds report datasets from the DAO layer."""

from dao.student_dao import StudentDAO
from dao.fee_dao import FeeDAO
from dao.course_dao import CourseDAO
from services.export_service import ExportService


class ReportService:
    def __init__(self):
        self.student_dao = StudentDAO()
        self.fee_dao = FeeDAO()
        self.course_dao = CourseDAO()

    def student_report_rows(self):
        students = self.student_dao.get_all()
        headers = ["ID", "First Name", "Last Name", "Email", "Phone", "Course", "Enrolled On"]
        rows = [
            [s.student_id, s.first_name, s.last_name, s.email or "", s.phone or "",
             getattr(s, "course_name", None) or "-", s.enrolled_on]
            for s in students
            if s is not None
        ]
        return headers, rows

    def fee_report_rows(self):
        fees = self.fee_dao.get_all()
        headers = ["Fee ID", "Student", "Amount Due", "Amount Paid", "Balance",
                    "Due Date", "Status"]
        rows = [
            [f.fee_id, f.student_name, f.amount_due, f.amount_paid, f.balance,
             f.due_date, f.status]
            for f in fees
            if f is not None
        ]
        return headers, rows

    def pending_fee_report_rows(self):
        fees = self.fee_dao.get_pending()
        headers = ["Fee ID", "Student", "Amount Due", "Amount Paid", "Balance",
                    "Due Date", "Status"]
        rows = [
            [f.fee_id, f.student_name, f.amount_due, f.amount_paid, f.balance,
             f.due_date, f.status]
            for f in fees
            if f is not None
        ]
        return headers, rows

    def export_student_report(self):
        headers, rows = self.student_report_rows()
        return ExportService.export_to_csv(rows, headers, "student_report")

    def export_fee_report(self):
        headers, rows = self.fee_report_rows()
        return ExportService.export_to_csv(rows, headers, "fee_report")

    def export_pending_fee_report(self):
        headers, rows = self.pending_fee_report_rows()
        return ExportService.export_to_csv(rows, headers, "pending_fee_report")

    def dashboard_summary(self):
        return {
            "total_students": self.student_dao.count_all(),
            "total_courses": len(self.course_dao.get_all()),
            "total_collected": self.fee_dao.total_collected(),
            "total_pending": self.fee_dao.total_pending(),
        }
