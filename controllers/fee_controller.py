"""controllers/fee_controller.py"""

from dao.fee_dao import FeeDAO
from services.validation_service import ValidationService
from utils.date_util import parse_date, today_str
from models.fee import Fee


class FeeController:
    def __init__(self):
        self.dao = FeeDAO()

    def list_all(self):
        return self.dao.get_all()

    def list_pending(self):
        return self.dao.get_pending()

    def history_for_student(self, student_id):
        return self.dao.get_by_student(student_id)

    def get(self, fee_id):
        return self.dao.get_by_id(fee_id)

    def add(self, data: dict):
        errors = ValidationService.validate_fee(data)
        if errors:
            return None, errors

        amount_due = float(data.get("amount_due", 0))
        amount_paid = float(data.get("amount_paid", 0) or 0)
        status = self._derive_status(amount_due, amount_paid, data.get("due_date"))

        fee = Fee(
            student_id=data["student_id"],
            amount_due=amount_due,
            amount_paid=amount_paid,
            due_date=parse_date(data.get("due_date", "")),
            payment_date=parse_date(data.get("payment_date", "")) if amount_paid > 0 else None,
            status=status,
            remarks=data.get("remarks", "").strip() or None,
        )
        new_id = self.dao.create(fee)
        return new_id, []

    def collect_payment(self, fee_id, payment_amount):
        """Record an additional payment against an existing fee record."""
        fee = self.dao.get_by_id(fee_id)
        if fee is None:
            return False, ["Fee record not found."]
        try:
            payment_amount = float(payment_amount)
        except (TypeError, ValueError):
            return False, ["Payment amount must be a number."]
        if payment_amount <= 0:
            return False, ["Payment amount must be greater than zero."]

        fee.amount_paid = float(fee.amount_paid) + payment_amount
        fee.payment_date = parse_date(today_str())
        fee.status = self._derive_status(float(fee.amount_due), float(fee.amount_paid), fee.due_date)
        rows = self.dao.update(fee)
        return rows > 0, []

    def update(self, fee_id, data: dict):
        errors = ValidationService.validate_fee(data)
        if errors:
            return False, errors

        amount_due = float(data.get("amount_due", 0))
        amount_paid = float(data.get("amount_paid", 0) or 0)
        status = self._derive_status(amount_due, amount_paid, data.get("due_date"))

        fee = Fee(
            fee_id=fee_id,
            student_id=data["student_id"],
            amount_due=amount_due,
            amount_paid=amount_paid,
            due_date=parse_date(data.get("due_date", "")),
            payment_date=parse_date(data.get("payment_date", "")) if amount_paid > 0 else None,
            status=status,
            remarks=data.get("remarks", "").strip() or None,
        )
        rows = self.dao.update(fee)
        return rows > 0, []

    def delete(self, fee_id):
        return self.dao.delete(fee_id) > 0

    @staticmethod
    def _derive_status(amount_due, amount_paid, due_date_str):
        if amount_paid <= 0:
            base_status = "Pending"
        elif amount_paid >= amount_due:
            return "Paid"
        else:
            base_status = "Partial"

        if due_date_str:
            due = parse_date(due_date_str) if isinstance(due_date_str, str) else due_date_str
            from datetime import date
            if due and due < date.today() and base_status != "Paid":
                return "Overdue"
        return base_status
