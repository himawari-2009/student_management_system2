"""controllers/teacher_controller.py"""

from dao.teacher_dao import TeacherDAO
from services.validation_service import ValidationService
from models.teacher import Teacher


class TeacherController:
    def __init__(self):
        self.dao = TeacherDAO()

    def list_all(self):
        return self.dao.get_all()

    def search(self, keyword):
        if not keyword:
            return self.dao.get_all()
        return self.dao.search(keyword)

    def get(self, teacher_id):
        return self.dao.get_by_id(teacher_id)

    def add(self, data: dict):
        errors = ValidationService.validate_teacher(data)
        if errors:
            return None, errors
        teacher = Teacher(
            first_name=data["first_name"].strip(),
            last_name=data["last_name"].strip(),
            email=data.get("email", "").strip() or None,
            phone=data.get("phone", "").strip() or None,
            subject=data.get("subject", "").strip() or None,
        )
        new_id = self.dao.create(teacher)
        return new_id, []

    def update(self, teacher_id, data: dict):
        errors = ValidationService.validate_teacher(data)
        if errors:
            return False, errors
        teacher = Teacher(
            teacher_id=teacher_id,
            first_name=data["first_name"].strip(),
            last_name=data["last_name"].strip(),
            email=data.get("email", "").strip() or None,
            phone=data.get("phone", "").strip() or None,
            subject=data.get("subject", "").strip() or None,
        )
        rows = self.dao.update(teacher)
        return rows > 0, []

    def delete(self, teacher_id):
        return self.dao.delete(teacher_id) > 0
