"""
dao/user_dao.py
Data Access Object for the `users` table — this is THE place where login
credentials are read from. Nothing here comes from config.py; every value
returned is fetched live from MySQL.
"""

from database.db_connection import get_connection
from models.user import User


class UserDAO:

    def get_by_username(self, username: str) -> User:
        """Fetch a single active user row by username, or None if not found."""
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM users WHERE username = %s AND is_active = 1",
                (username,),
            )
            row = cursor.fetchone()
            return User.from_row(row)
        finally:
            cursor.close()

    def get_all(self):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM users ORDER BY username")
            return [User.from_row(r) for r in cursor.fetchall()]
        finally:
            cursor.close()

    def create_user(self, username, password_hash, full_name, role="staff"):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                """INSERT INTO users (username, password_hash, full_name, role, is_active)
                   VALUES (%s, %s, %s, %s, 1)""",
                (username, password_hash, full_name, role),
            )
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()

    def update_password(self, username, new_password_hash):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE users SET password_hash = %s WHERE username = %s",
                (new_password_hash, username),
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def deactivate_user(self, username):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE users SET is_active = 0 WHERE username = %s", (username,)
            )
            conn.commit()
            return cursor.rowcount
        finally:
            cursor.close()

    def username_exists(self, username) -> bool:
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT 1 FROM users WHERE username = %s", (username,))
            return cursor.fetchone() is not None
        finally:
            cursor.close()
