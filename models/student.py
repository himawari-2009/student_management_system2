"""models/student.py"""

class Student:
    def __init__(self, student_id=None, first_name="", last_name="", email="",
                 phone="", date_of_birth=None, gender="Male", address="",
                 course_id=None, course_name=None, enrolled_on=None, created_at=None):
        self.student_id = student_id
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone = phone
        self.date_of_birth = date_of_birth
        self.gender = gender
        self.address = address
        self.course_id = course_id
        self.course_name = course_name  # populated by joined queries
        self.enrolled_on = enrolled_on
        self.created_at = created_at

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @staticmethod
    def from_row(row):
        if row is None:
            return None
        return Student(
            student_id=row.get("student_id"),
            first_name=row.get("first_name"),
            last_name=row.get("last_name"),
            email=row.get("email"),
            phone=row.get("phone"),
            date_of_birth=row.get("date_of_birth"),
            gender=row.get("gender"),
            address=row.get("address"),
            course_id=row.get("course_id"),
            course_name=row.get("course_name"),
            enrolled_on=row.get("enrolled_on"),
            created_at=row.get("created_at"),
        )
