"""controllers/student_controller.py"""

from dao.student_dao import StudentDAO
from services.validation_service import ValidationService
from utils.date_util import parse_date

from models.student import Student


class StudentController:
    def __init__(self):
        self.dao = StudentDAO()

    def list_all(self):
        return self.dao.get_all()

    def search(self, keyword):
        if not keyword:
            return self.dao.get_all()
        return self.dao.search(keyword)

    def get(self, student_id):
        return self.dao.get_by_id(student_id)

    def add(self, data: dict):
        errors = ValidationService.validate_student(data)
        if errors:
            return None, errors
        student = Student(
            first_name=data["first_name"].strip(),
            last_name=data["last_name"].strip(),
            email=data.get("email", "").strip() or None,
            phone=data.get("phone", "").strip() or None,
            date_of_birth=parse_date(data.get("date_of_birth", "")),
            gender=data.get("gender", "Male"),
            address=data.get("address", "").strip() or None,
            course_id=data.get("course_id") or None,
            enrolled_on=parse_date(data.get("enrolled_on", "")) or None,
        )
        new_id = self.dao.create(student)
        return new_id, []

    def update(self, student_id, data: dict):
        errors = ValidationService.validate_student(data)
        if errors:
            return False, errors
        student = Student(
            student_id=student_id,
            first_name=data["first_name"].strip(),
            last_name=data["last_name"].strip(),
            email=data.get("email", "").strip() or None,
            phone=data.get("phone", "").strip() or None,
            date_of_birth=parse_date(data.get("date_of_birth", "")),
            gender=data.get("gender", "Male"),
            address=data.get("address", "").strip() or None,
            course_id=data.get("course_id") or None,
        )
        rows = self.dao.update(student)
        return rows > 0, []

    def delete(self, student_id):
        return self.dao.delete(student_id) > 0
