"""
tests/test_course.py
Unit tests for CourseController using a mocked CourseDAO (no live MySQL
connection required).
"""

import unittest
from typing import Any, cast
from unittest.mock import MagicMock

from controllers.course_controller import CourseController


class TestCourseController(unittest.TestCase):
    def setUp(self):
        self.controller = CourseController()
        self.controller.dao = MagicMock()

    def test_add_missing_code_fails(self):
        new_id, errors = self.controller.add({
            "course_code": "", "course_name": "Math 101", "credits": "3",
        })
        self.assertIsNone(new_id)
        self.assertTrue(any("Course code" in e for e in errors))

    def test_add_invalid_credits_fails(self):
        new_id, errors = self.controller.add({
            "course_code": "MTH101", "course_name": "Math 101", "credits": "abc",
        })
        self.assertIsNone(new_id)
        self.assertTrue(any("Credits" in e for e in errors))

    def test_add_success(self):
        cast(Any, self.controller.dao.create).return_value = 7
        new_id, errors = self.controller.add({
            "course_code": "MTH101", "course_name": "Math 101",
            "credits": "3", "teacher_id": None,
        })
        self.assertEqual(errors, [])
        self.assertEqual(new_id, 7)

    def test_delete_calls_dao(self):
        cast(Any, self.controller.dao.delete).return_value = 1
        result = self.controller.delete(3)
        self.assertTrue(result)
        cast(Any, self.controller.dao.delete).assert_called_once_with(3)


if __name__ == "__main__":
    unittest.main()
