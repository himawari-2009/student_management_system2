"""dao/fee_dao.py"""

from database.db_connection import get_connection
from models.fee import Fee

BASE_SELECT = """
    SELECT f.*, CONCAT(s.first_name, ' ', s.last_name) AS student_name
    FROM fees f
    JOIN students s ON f.student_id = s.student_id
"""


class FeeDAO:

    def get_all(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(BASE_SELECT + " ORDER BY f.fee_id DESC")
            return [Fee.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def get_by_id(self, fee_id):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(BASE_SELECT + " WHERE f.fee_id = %s", (fee_id,))
            return Fee.from_row(cursor.fetchone())
        finally:
            cursor.close()

    def get_by_student(self, student_id):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                BASE_SELECT + " WHERE f.student_id = %s ORDER BY f.fee_id DESC",
                (student_id,),
            )
            return [Fee.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def get_pending(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                BASE_SELECT + " WHERE f.status IN ('Pending','Partial','Overdue') "
                               "ORDER BY f.due_date ASC"
            )
            return [Fee.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def create(self, fee: Fee):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO fees (student_id, amount_due, amount_paid, due_date,
                   payment_date, status, remarks)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (fee.student_id, fee.amount_due, fee.amount_paid, fee.due_date,
                 fee.payment_date, fee.status, fee.remarks),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()

    def update(self, fee: Fee):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """UPDATE fees SET amount_due=%s, amount_paid=%s, due_date=%s,
                   payment_date=%s, status=%s, remarks=%s WHERE fee_id=%s""",
                (fee.amount_due, fee.amount_paid, fee.due_date, fee.payment_date,
                 fee.status, fee.remarks, fee.fee_id),
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def delete(self, fee_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM fees WHERE fee_id = %s", (fee_id,))
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def total_collected(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT COALESCE(SUM(amount_paid), 0) AS total_collected FROM fees"
            )
            row = cursor.fetchone()
            return (
                row.get("total_collected", 0)
                if isinstance(row, dict)
                else row[0]
            ) if row is not None else 0
        finally:
            cursor.close()

    def total_pending(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT COALESCE(SUM(amount_due - amount_paid),0) AS total_pending "
                "FROM fees WHERE status IN ('Pending','Partial','Overdue')"
            )
            row = cursor.fetchone()
            return (
                row.get("total_pending", 0)
                if isinstance(row, dict)
                else row[0]
            ) if row is not None else 0
        finally:
            cursor.close()
