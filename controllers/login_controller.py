"""controllers/login_controller.py
Connects the login view to AuthService (which checks the DB)."""

from services.auth_service import AuthService
from services.validation_service import ValidationService


class LoginController:
    def __init__(self):
        self.auth_service = AuthService()

    def login(self, username, password):
        """
        Returns (user_or_none, list_of_errors).
        If validation fails, user is None and errors describe why.
        If authentication fails, user is None and errors == ['Invalid username or password.']
        """
        errors = ValidationService.validate_login(username, password)
        if errors:
            return None, errors

        user = self.auth_service.authenticate(username, password)
        if user is None:
            return None, ["Invalid username or password."]

        return user, []
