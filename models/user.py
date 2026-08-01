"""models/user.py - represents a row in the `users` (login accounts) table."""

class User:
    def __init__(self, user_id=None, username="", password_hash="", full_name="",
                 role="staff", is_active=1, created_at=None):
        self.user_id = user_id
        self.username = username
        self.password_hash = password_hash
        self.full_name = full_name
        self.role = role
        self.is_active = is_active
        self.created_at = created_at

    @staticmethod
    def from_row(row):
        if row is None:
            return None
        return User(
            user_id=row.get("user_id"),
            username=row.get("username"),
            password_hash=row.get("password_hash"),
            full_name=row.get("full_name"),
            role=row.get("role"),
            is_active=row.get("is_active"),
            created_at=row.get("created_at"),
        )

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"
