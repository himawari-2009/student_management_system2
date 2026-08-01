"""dao/student_dao.py"""

from typing import Any

from database.db_connection import get_connection
from models.student import Student

BASE_SELECT = """
    SELECT s.*, c.course_name AS course_name
    FROM students s
    LEFT JOIN courses c ON s.course_id = c.course_id
"""


class StudentDAO:

    def get_all(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(BASE_SELECT + " ORDER BY s.student_id DESC")
            return [Student.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def get_by_id(self, student_id):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(BASE_SELECT + " WHERE s.student_id = %s", (student_id,))
            return Student.from_row(cursor.fetchone())
        finally:
            cursor.close()

    def search(self, keyword):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            like = f"%{keyword}%"
            cursor.execute(
                BASE_SELECT + """ WHERE s.first_name LIKE %s OR s.last_name LIKE %s
                   OR s.email LIKE %s OR s.phone LIKE %s
                   ORDER BY s.student_id DESC""",
                (like, like, like, like),
            )
            return [Student.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def create(self, student: Student):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO students
                   (first_name, last_name, email, phone, date_of_birth, gender,
                    address, course_id, enrolled_on)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (student.first_name, student.last_name, student.email, student.phone,
                 student.date_of_birth, student.gender, student.address,
                 student.course_id, student.enrolled_on),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()

    def update(self, student: Student):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """UPDATE students SET first_name=%s, last_name=%s, email=%s, phone=%s,
                   date_of_birth=%s, gender=%s, address=%s, course_id=%s
                   WHERE student_id=%s""",
                (student.first_name, student.last_name, student.email, student.phone,
                 student.date_of_birth, student.gender, student.address,
                 student.course_id, student.student_id),
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def delete(self, student_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def count_all(self):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT COUNT(*) AS total_students FROM students")
            row: Any = cursor.fetchone()
            return row[0] if row is not None else 0
        finally:
            cursor.close()

    def get_all_for_dropdown(self):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT student_id, first_name, last_name FROM students ORDER BY first_name"
            )
            return [(sid, f"{fn} {ln}") for sid, fn, ln in cursor.fetchall()]
        finally:
            cursor.close()
