from rest_framework import permissions
from django.shortcuts import get_object_or_404
from applications.academic_information.models import ExtraInfo
from applications.globals.models import User


class IsFacultyStaffOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow faculty and staff to edit it.
    """

    def has_permission(self, request, view):
        # Read permissions are allowed to any request,
        # so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True
        #only faculty and staff are able to make post request 
        return not request.user.holds_designations.filter(designation__name='student').exists()

class IsFeedbackEligible(permissions.BasePermission):
    """
    Custom permission allowing only Students and Faculty to submit feedback.
    """
    def has_permission(self, request, view):
        has_fac = request.user.holds_designations.filter(designation__name__iexact='faculty').exists()
        has_stu = request.user.holds_designations.filter(designation__name__iexact='student').exists()
        return has_fac or has_stu

class IsHOD(permissions.BasePermission):
    """
    Custom permission for HOD only.
    """
    def has_permission(self, request, view):
        return request.user.holds_designations.filter(designation__name__iexact='hod').exists()

class IsFaculty(permissions.BasePermission):
    """
    Faculty and HOD — HOD inherits faculty privileges (BR-DEPT-005).
    """
    def has_permission(self, request, view):
        return request.user.holds_designations.filter(
            designation__name__in=['faculty', 'Faculty', 'HOD', 'hod']
        ).exists()

class IsDeptAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.holds_designations.filter(designation__name__iexact='dept_admin').exists()

class IsHODOrDeptAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.holds_designations.filter(designation__name__in=['HOD', 'hod', 'dept_admin']).exists()
