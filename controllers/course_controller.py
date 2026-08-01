"""controllers/course_controller.py"""

from dao.course_dao import CourseDAO
from services.validation_service import ValidationService
from models.course import Course


class CourseController:
    def __init__(self):
        self.dao = CourseDAO()

    def list_all(self):
        return self.dao.get_all()

    def search(self, keyword):
        if not keyword:
            return self.dao.get_all()
        return self.dao.search(keyword)

    def get(self, course_id):
        return self.dao.get_by_id(course_id)

    def add(self, data: dict):
        errors = ValidationService.validate_course(data)
        if errors:
            return None, errors
        course = Course(
            course_code=data["course_code"].strip(),
            course_name=data["course_name"].strip(),
            credits=int(float(data.get("credits", 3))),
            teacher_id=data.get("teacher_id") or None,
        )
        new_id = self.dao.create(course)
        return new_id, []

    def update(self, course_id, data: dict):
        errors = ValidationService.validate_course(data)
        if errors:
            return False, errors
        course = Course(
            course_id=course_id,
            course_code=data["course_code"].strip(),
            course_name=data["course_name"].strip(),
            credits=int(float(data.get("credits", 3))),
            teacher_id=data.get("teacher_id") or None,
        )
        rows = self.dao.update(course)
        return rows > 0, []

    def delete(self, course_id):
        return self.dao.delete(course_id) > 0
