"""models/teacher.py"""

class Teacher:
    def __init__(self, teacher_id=None, first_name="", last_name="", email="",
                 phone="", subject="", created_at=None):
        self.teacher_id = teacher_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone = phone
        self.subject = subject
        self.created_at = created_at

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @staticmethod
    def from_row(row):
        if row is None:
            return None
        return Teacher(
            teacher_id=row.get("teacher_id"),
            first_name=row.get("first_name"),
            last_name=row.get("last_name"),
            email=row.get("email"),
            phone=row.get("phone"),
            subject=row.get("subject"),
            created_at=row.get("created_at"),
        )
