"""dao/teacher_dao.py"""

from database.db_connection import get_connection
from models.teacher import Teacher


class TeacherDAO:

    def get_all(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM teachers ORDER BY teacher_id DESC")
            return [Teacher.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def get_by_id(self, teacher_id):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM teachers WHERE teacher_id = %s", (teacher_id,))
            return Teacher.from_row(cursor.fetchone())
        finally:
            cursor.close()

    def search(self, keyword):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            like = f"%{keyword}%"
            cursor.execute(
                """SELECT * FROM teachers
                   WHERE first_name LIKE %s OR last_name LIKE %s
                      OR email LIKE %s OR subject LIKE %s
                   ORDER BY teacher_id DESC""",
                (like, like, like, like),
            )
            return [Teacher.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def create(self, teacher: Teacher):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO teachers (first_name, last_name, email, phone, subject)
                   VALUES (%s, %s, %s, %s, %s)""",
                (teacher.first_name, teacher.last_name, teacher.email,
                 teacher.phone, teacher.subject),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()

    def update(self, teacher: Teacher):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """UPDATE teachers SET first_name=%s, last_name=%s, email=%s,
                   phone=%s, subject=%s WHERE teacher_id=%s""",
                (teacher.first_name, teacher.last_name, teacher.email,
                 teacher.phone, teacher.subject, teacher.teacher_id),
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def get_all_for_dropdown(self):
        """Returns list of (teacher_id, 'First Last') tuples for combo boxes."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT teacher_id, first_name, last_name FROM teachers ORDER BY first_name"
            )
            return [(tid, f"{fn} {ln}") for tid, fn, ln in cursor.fetchall()]
        finally:
            cursor.close()

    def delete(self, teacher_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM teachers WHERE teacher_id = %s", (teacher_id,))
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()
