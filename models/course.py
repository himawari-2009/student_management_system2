"""models/course.py"""

class Course:
    def __init__(self, course_id=None, course_code="", course_name="",
                 credits=3, teacher_id=None, teacher_name=None, created_at=None):
        self.course_id = course_id
        self.course_code = course_code
        self.course_name = course_name
        self.credits = credits
        self.teacher_id = teacher_id
        self.teacher_name = teacher_name  # populated by joined queries
        self.created_at = created_at

    @staticmethod
    def from_row(row):
        if row is None:
            return None
        return Course(
            course_id=row.get("course_id"),
            course_code=row.get("course_code"),
            course_name=row.get("course_name"),
            credits=row.get("credits"),
            teacher_id=row.get("teacher_id"),
            teacher_name=row.get("teacher_name"),
            created_at=row.get("created_at"),
        )
