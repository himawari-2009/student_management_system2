"""
tests/test_login.py
Unit tests for AuthService using a mocked UserDAO — verifies that
authentication logic hashes passwords correctly and compares against
the (mocked) database row, without needing a live MySQL connection.
"""

import unittest
from typing import Any, cast
from unittest.mock import MagicMock

from services.auth_service import AuthService
from models.user import User


class TestAuthService(unittest.TestCase):
    def setUp(self):
        self.auth_service = AuthService()
        self.auth_service.user_dao = MagicMock()

    def test_hash_password_is_deterministic(self):
        h1 = AuthService.hash_password("secret123")
        h2 = AuthService.hash_password("secret123")
        self.assertEqual(h1, h2)
        self.assertEqual(len(h1), 64)  # sha256 hex digest length

    def test_authenticate_success(self):
        correct_hash = AuthService.hash_password("mypassword")
        cast(Any, self.auth_service.user_dao.get_by_username).return_value = User(
            user_id=1, username="admin", password_hash=correct_hash,
            full_name="Admin", role="admin", is_active=1,
        )
        user = self.auth_service.authenticate("admin", "mypassword")
        self.assertIsNotNone(user)
        authenticated_user = cast(User, user)
        self.assertEqual(authenticated_user.username, "admin")

    def test_authenticate_wrong_password(self):
        correct_hash = AuthService.hash_password("mypassword")
        cast(Any, self.auth_service.user_dao.get_by_username).return_value = User(
            user_id=1, username="admin", password_hash=correct_hash,
            full_name="Admin", role="admin", is_active=1,
        )
        user = self.auth_service.authenticate("admin", "wrongpassword")
        self.assertIsNone(user)

    def test_authenticate_unknown_user(self):
        cast(Any, self.auth_service.user_dao.get_by_username).return_value = None
        user = self.auth_service.authenticate("ghost", "whatever")
        self.assertIsNone(user)

    def test_authenticate_empty_fields(self):
        self.assertIsNone(self.auth_service.authenticate("", ""))
        self.assertIsNone(self.auth_service.authenticate("admin", ""))
        self.assertIsNone(self.auth_service.authenticate("", "pass"))


if __name__ == "__main__":
    unittest.main()
