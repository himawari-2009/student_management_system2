"""
main.py
Application entry point.

Flow:
  1. Show the login screen (views/login.py).
  2. LoginView -> LoginController -> AuthService -> UserDAO authenticates
     the entered username/password against the `users` table in MySQL.
  3. On success, launch the Dashboard (views/dashboard.py) for that user.
  4. On logout, return to the login screen.
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.helper import get_logger
from views.login import LoginView
from views.dashboard import DashboardView

logger = get_logger("main")


def start_dashboard(user):
    dashboard = DashboardView(user, on_logout=start_login)
    dashboard.mainloop()


def start_login():
    login = LoginView(on_login_success=start_dashboard)
    login.mainloop()


def main():
    logger.info("Application starting...")
    try:
        start_login()
    except Exception as e:
        logger.exception("Fatal error: %s", e)
        raise
    logger.info("Application closed.")


if __name__ == "__main__":
    main()
