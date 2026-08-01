"""
config.py
Application configuration settings (DB connection settings).

IMPORTANT: Application login username/password are NOT stored here.
They live in the MySQL `users` table and are verified against the
database at login time (see services/auth_service.py + dao/user_dao.py).
This file only holds the settings needed to CONNECT to the MySQL server.
"""

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",          # MySQL server user (not an app login account)
    "password": "13012009",      # MySQL server password (not an app login account)
    "database": "student_management_system",
}

APP_NAME = "Student Management System"
APP_VERSION = "1.0.0"

LOGIN_WINDOW_SIZE = "420x430"
MAIN_WINDOW_SIZE = "1150x680"

LOG_FILE_PATH = "logs/application.log"
REPORTS_DIR = "reports"
