"""services/validation_service.py - business-level validation for forms."""

from utils.validator import is_valid_email, is_valid_phone, is_non_empty, is_valid_number


class ValidationService:

    @staticmethod
    def validate_student(data: dict):
        errors = []
        if not is_non_empty(data.get("first_name") or ""):
            errors.append("First name is required.")
        if not is_non_empty(data.get("last_name") or ""):
            errors.append("Last name is required.")
        if not is_valid_email(data.get("email") or ""):
            errors.append("Email format is invalid.")
        if not is_valid_phone(data.get("phone") or ""):
            errors.append("Phone number format is invalid.")
        return errors

    @staticmethod
    def validate_teacher(data: dict):
        errors = []
        if not is_non_empty(data.get("first_name") or ""):
            errors.append("First name is required.")
        if not is_non_empty(data.get("last_name") or ""):
            errors.append("Last name is required.")
        if not is_valid_email(data.get("email") or ""):
            errors.append("Email format is invalid.")
        if not is_valid_phone(data.get("phone") or ""):
            errors.append("Phone number format is invalid.")
        return errors

    @staticmethod
    def validate_course(data: dict):
        errors = []
        if not is_non_empty(data.get("course_code") or ""):
            errors.append("Course code is required.")
        if not is_non_empty(data.get("course_name") or ""):
            errors.append("Course name is required.")
        if not is_valid_number(data.get("credits") or ""):
            errors.append("Credits must be a number.")
        return errors

    @staticmethod
    def validate_fee(data: dict):
        errors = []
        if not data.get("student_id"):
            errors.append("Please select a student.")
        if not is_valid_number(data.get("amount_due") or ""):
            errors.append("Amount due must be a number.")
        if not is_valid_number(data.get("amount_paid") or "0"):
            errors.append("Amount paid must be a number.")
        return errors

    @staticmethod
    def validate_login(username, password):
        errors = []
        if not is_non_empty(username):
            errors.append("Username is required.")
        if not is_non_empty(password):
            errors.append("Password is required.")
        return errors
