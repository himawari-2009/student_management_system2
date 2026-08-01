"""
services/auth_service.py
Authentication business logic.

This is the layer that makes the login screen validate against the
DATABASE instead of config.py: it hashes the password the user typed
and compares it with the password_hash stored in the `users` table
(fetched live via UserDAO -> MySQL). No credentials are hardcoded here.
"""

import hashlib

from dao.user_dao import UserDAO
from utils.helper import get_logger

logger = get_logger(__name__)


class AuthService:
    def __init__(self):
        self.user_dao = UserDAO()

    @staticmethod
    def hash_password(plain_password: str) -> str:
        return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()

    def authenticate(self, username: str, plain_password: str):
        """
        Look up `username` in the database and compare its stored hash
        with the hash of the entered password.

        Returns the User object on success, or None on failure.
        """
        if not username or not plain_password:
            return None

        user = self.user_dao.get_by_username(username.strip())
        if user is None:
            logger.info("Login failed: unknown username '%s'", username)
            return None

        entered_hash = self.hash_password(plain_password)
        if entered_hash == user.password_hash:
            logger.info("Login success for user '%s'", username)
            return user

        logger.info("Login failed: bad password for user '%s'", username)
        return None

    def register_user(self, username, plain_password, full_name, role="staff"):
        if self.user_dao.username_exists(username):
            raise ValueError(f"Username '{username}' already exists.")
        password_hash = self.hash_password(plain_password)
        return self.user_dao.create_user(username, password_hash, full_name, role)

    def change_password(self, username, new_plain_password):
        new_hash = self.hash_password(new_plain_password)
        return self.user_dao.update_password(username, new_hash)
