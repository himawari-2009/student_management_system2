"""dao/course_dao.py"""

from database.db_connection import get_connection
from models.course import Course

BASE_SELECT = """
    SELECT c.*, CONCAT(t.first_name, ' ', t.last_name) AS teacher_name
    FROM courses c
    LEFT JOIN teachers t ON c.teacher_id = t.teacher_id
"""


class CourseDAO:

    def get_all(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(BASE_SELECT + " ORDER BY c.course_id DESC")
            return [Course.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def get_by_id(self, course_id):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(BASE_SELECT + " WHERE c.course_id = %s", (course_id,))
            return Course.from_row(cursor.fetchone())
        finally:
            cursor.close()

    def search(self, keyword):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            like = f"%{keyword}%"
            cursor.execute(
                BASE_SELECT + """ WHERE c.course_name LIKE %s OR c.course_code LIKE %s
                   ORDER BY c.course_id DESC""",
                (like, like),
            )
            return [Course.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def create(self, course: Course):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO courses (course_code, course_name, credits, teacher_id)
                   VALUES (%s, %s, %s, %s)""",
                (course.course_code, course.course_name, course.credits, course.teacher_id),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()

    def update(self, course: Course):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """UPDATE courses SET course_code=%s, course_name=%s, credits=%s,
                   teacher_id=%s WHERE course_id=%s""",
                (course.course_code, course.course_name, course.credits,
                 course.teacher_id, course.course_id),
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def delete(self, course_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM courses WHERE course_id = %s", (course_id,))
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def get_all_for_dropdown(self):
        """Returns list of (course_id, 'CODE - Name') tuples for combo boxes."""
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT course_id, course_code, course_name FROM courses ORDER BY course_name")
            return [(cid, f"{code} - {name}") for cid, code, name in cursor.fetchall()]
        finally:
            cursor.close()
