"""utils/validator.py - reusable input validation helpers."""

import re

EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_REGEX = re.compile(r"^[0-9+\-\s()]{7,20}$")


def is_valid_email(email: str) -> bool:
    if not email:
        return True  # email optional in some forms
    return bool(EMAIL_REGEX.match(email.strip()))


def is_valid_phone(phone: str) -> bool:
    if not phone:
        return True
    return bool(PHONE_REGEX.match(phone.strip()))


def is_non_empty(value: str) -> bool:
    return value is not None and value.strip() != ""


def is_valid_number(value: str) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False
