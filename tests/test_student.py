"""
tests/test_student.py
Unit tests for StudentController using a mocked StudentDAO (no live MySQL
connection required).
"""

import unittest
from unittest.mock import MagicMock

from controllers.student_controller import StudentController


class TestStudentController(unittest.TestCase):
    def setUp(self):
        self.controller = StudentController()
        self.dao = MagicMock()
        self.controller.dao = self.dao

    def test_add_missing_first_name_fails(self):
        new_id, errors = self.controller.add({
            "first_name": "", "last_name": "Doe", "email": "", "phone": "",
        })
        self.assertIsNone(new_id)
        self.assertTrue(any("First name" in e for e in errors))

    def test_add_invalid_email_fails(self):
        new_id, errors = self.controller.add({
            "first_name": "John", "last_name": "Doe",
            "email": "not-an-email", "phone": "",
        })
        self.assertIsNone(new_id)
        self.assertTrue(any("Email" in e for e in errors))

    def test_add_success_calls_dao_create(self):
        self.dao.configure_mock(**{"create.return_value": 42})
        new_id, errors = self.controller.add({
            "first_name": "John", "last_name": "Doe",
            "email": "john@example.com", "phone": "1234567",
            "date_of_birth": "", "gender": "Male", "address": "",
            "course_id": None, "enrolled_on": "",
        })
        self.assertEqual(errors, [])
        self.assertEqual(new_id, 42)
        self.dao.create.assert_called_once()

    def test_update_success_calls_dao_update(self):
        self.dao.update = MagicMock(return_value=1)
        success, errors = self.controller.update(5, {
            "first_name": "Jane", "last_name": "Doe",
            "email": "jane@example.com", "phone": "1234567",
            "date_of_birth": "", "gender": "Female", "address": "",
            "course_id": None,
        })
        self.assertTrue(success)
        self.assertEqual(errors, [])
        self.dao.update.assert_called_once()

    def test_delete_calls_dao(self):
        self.controller.dao.delete = MagicMock(return_value=1)
        result = self.controller.delete(5)
        self.assertTrue(result)
        self.dao.delete.assert_called_once_with(5)


if __name__ == "__main__":
    unittest.main()
