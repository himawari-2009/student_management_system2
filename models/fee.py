"""models/fee.py"""

class Fee:
    def __init__(self, fee_id=None, student_id=None, student_name=None,
                 amount_due=0, amount_paid=0, due_date=None, payment_date=None,
                 status="Pending", remarks="", created_at=None):
        self.fee_id = fee_id
        self.student_id = student_id
        self.student_name = student_name  # populated by joined queries
        self.amount_due = amount_due
        self.amount_paid = amount_paid
        self.due_date = due_date
        self.payment_date = payment_date
        self.status = status
        self.remarks = remarks
        self.created_at = created_at

    @property
    def balance(self):
        try:
            return float(self.amount_due) - float(self.amount_paid)
        except (TypeError, ValueError):
            return 0

    @staticmethod
    def from_row(row):
        if row is None:
            return None
        return Fee(
            fee_id=row.get("fee_id"),
            student_id=row.get("student_id"),
            student_name=row.get("student_name"),
            amount_due=row.get("amount_due"),
            amount_paid=row.get("amount_paid"),
            due_date=row.get("due_date"),
            payment_date=row.get("payment_date"),
            status=row.get("status"),
            remarks=row.get("remarks"),
            created_at=row.get("created_at"),
        )
