"""
tests/test_api.py — Department Module
Basic API endpoint accessibility tests.
"""
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status


class DepartmentAPIAccessTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_information_endpoint_accessible(self):
        response = self.client.get('/dep/api/information/')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN])

    def test_labs_endpoint_accessible(self):
        response = self.client.get('/dep/api/labs/')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN])

    def test_feedback_endpoint_accessible(self):
        response = self.client.get('/dep/api/feedback/')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN])

    def test_facilities_endpoint_accessible(self):
        response = self.client.get('/dep/api/facilities/')
        self.assertIn(response.status_code, [status.HTTP_200_OK, status.HTTP_403_FORBIDDEN])
