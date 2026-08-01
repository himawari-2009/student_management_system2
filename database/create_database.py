"""
database/create_database.py

Run this ONCE (or whenever you want to reset the schema) to:
  1. Create the database and all tables from sql/student_db.sql
  2. Seed a default application login user (into the `users` table)

Usage:
    python database/create_database.py

This is what makes the login screen's credentials come from the database:
after running this script, `admin` / `admin123` exists as a ROW in MySQL,
not as a value in any Python config file.
"""

import os
import sys
import hashlib

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import mysql.connector
from config import DB_CONFIG

SQL_FILE = os.path.join(os.path.dirname(__file__), "sql", "student_db.sql")

DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "admin123"
DEFAULT_FULL_NAME = "System Administrator"
DEFAULT_ROLE = "admin"


def hash_password(plain_password: str) -> str:
    return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()


def run_schema(cursor):
    with open(SQL_FILE, "r", encoding="utf-8") as f:
        sql_script = f.read()

    # Split on semicolons that terminate statements (schema has no
    # semicolons inside strings/procedures, so a simple split is fine here).
    statements = [s.strip() for s in sql_script.split(";") if s.strip()]
    for statement in statements:
        cursor.execute(statement)


def seed_default_user(cursor):
    cursor.execute(
        "SELECT COUNT(*) FROM users WHERE username = %s", (DEFAULT_USERNAME,)
    )
    (count,) = cursor.fetchone()
    if count == 0:
        cursor.execute(
            """
            INSERT INTO users (username, password_hash, full_name, role, is_active)
            VALUES (%s, %s, %s, %s, 1)
            """,
            (
                DEFAULT_USERNAME,
                hash_password(DEFAULT_PASSWORD),
                DEFAULT_FULL_NAME,
                DEFAULT_ROLE,
            ),
        )
        print(f"Seeded default login user -> username: '{DEFAULT_USERNAME}', "
              f"password: '{DEFAULT_PASSWORD}' (change this after first login!)")
    else:
        print(f"Default user '{DEFAULT_USERNAME}' already exists — skipping seed.")


def main():
    connection = mysql.connector.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
    )
    cursor = connection.cursor()
    try:
        print("Creating database & tables from student_db.sql ...")
        run_schema(cursor)
        connection.commit()
        print("Schema created successfully.")

        # Reconnect selecting the database explicitly (some connectors need this)
        cursor.execute(f"USE {DB_CONFIG['database']}")
        seed_default_user(cursor)
        connection.commit()
        print("Database setup complete.")
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    main()
