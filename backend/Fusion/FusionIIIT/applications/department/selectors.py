"""
selectors.py — Department Module
Centralized read-only DB query layer (no business logic).
All ORM .objects. calls from views.py and api/views.py have been moved here.
"""
from applications.globals.models import ExtraInfo, DepartmentInfo
from .models import Announcements, SpecialRequest, Information, Lab, Feedback, Facility


# ─── User / ExtraInfo ──────────────────────────────────────────────────────────

def get_extra_info_by_user(user):
    return ExtraInfo.objects.select_related('user', 'department').filter(user=user).first()


def get_extra_info_by_id(pk):
    return ExtraInfo.objects.select_related('user', 'department').get(id=pk)


def get_faculty_by_department(department_name):
    return ExtraInfo.objects.filter(department__name=department_name, user_type='faculty')


def get_staff():
    return ExtraInfo.objects.filter(user_type='staff')


def get_alumni_by_department(department_name):
    return ExtraInfo.objects.filter(department__name=department_name, user_type='alumni')


# ─── Announcements ─────────────────────────────────────────────────────────────

from django.db.models import Q

def get_announcements_by_department(department):
    if department.upper() == "ALL":
        return Announcements.objects.all().order_by("-ann_date")
    return Announcements.objects.filter(Q(department__iexact=department) | Q(department__iexact="ALL")).order_by("-ann_date")


def get_all_announcements():
    return {
        "cse": get_announcements_by_department("CSE"),
        "ece": get_announcements_by_department("ECE"),
        "me":  get_announcements_by_department("ME"),
        "sm":  get_announcements_by_department("SM"),
        "all": get_announcements_by_department("ALL"),
    }


# ─── Special Requests ──────────────────────────────────────────────────────────

def get_requests_by_maker(user_info):
    return SpecialRequest.objects.filter(request_maker=user_info)


def get_requests_by_receiver(username):
    return SpecialRequest.objects.filter(request_receiver=username)


def get_request_by_id(pk):
    return SpecialRequest.objects.filter(id=pk)


# ─── Department Information ────────────────────────────────────────────────────

def get_all_department_information():
    return Information.objects.all()


def get_department_info_by_id(department_id):
    return Information.objects.filter(department_id=department_id).first()


def get_department_info_record(department_name):
    return DepartmentInfo.objects.filter(name=department_name).first()


# ─── Labs ──────────────────────────────────────────────────────────────────────

def get_all_labs():
    return Lab.objects.all()


def get_lab_by_id(pk):
    return Lab.objects.get(id=pk)


# ─── Feedback ──────────────────────────────────────────────────────────────────

def get_students_by_filter(filter_criteria):
    """Return Student queryset filtered by arbitrary criteria (e.g. programme, batch, department)."""
    from applications.academic_information.models import Student
    return Student.objects.filter(id__user_type='student', **filter_criteria).select_related('id')


def get_all_feedback():
    return Feedback.objects.all()


# ─── Facilities ────────────────────────────────────────────────────────────────

def get_all_facilities():
    return Facility.objects.all()


def get_facility_by_id(pk):
    return Facility.objects.get(id=pk)


def get_facilities_by_ids(id_list):
    return Facility.objects.filter(id__in=id_list)
