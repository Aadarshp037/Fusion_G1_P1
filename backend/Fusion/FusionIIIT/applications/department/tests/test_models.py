"""
tests/test_models.py — Department Module
Basic model tests to verify TextChoices and model integrity.
"""
from django.test import TestCase
from applications.department.models import SpecialRequest, Announcements


class SpecialRequestStatusChoicesTest(TestCase):
    def test_status_choices_exist(self):
        self.assertEqual(SpecialRequest.Status.PENDING, 'Pending')
        self.assertEqual(SpecialRequest.Status.APPROVED, 'Approved')
        self.assertEqual(SpecialRequest.Status.DENIED, 'Denied')


class AnnouncementDepartmentChoicesTest(TestCase):
    def test_department_choices_exist(self):
        self.assertEqual(Announcements.Department.CSE, 'CSE')
        self.assertEqual(Announcements.Department.ALL, 'ALL')
