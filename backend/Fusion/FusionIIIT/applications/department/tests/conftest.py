"""
conftest.py — Base Test Setup for Department Module (05)
=========================================================

SETUP INSTRUCTIONS FOR TEAMMATE:
─────────────────────────────────
Step 1: Put this entire DEPT05_Tests/ folder inside:
        FusionIIIT/applications/department/tests/

Step 2: Make sure __init__.py exists in that tests/ folder.
        If not, create an empty one.

Step 3: FIRST run this to find the actual URL prefix your module uses:
        python manage.py show_urls | grep -i dept
        Then replace "DEPT_URL_PREFIX" below with the real prefix.
        It will be something like: /api/department/ or /department/ or /dept/

Step 4: Run tests with:
        python manage.py test applications.department.tests -v 2 \
          --testrunner=applications.department.tests.runner.ReportingTestRunner

─────────────────────────────────
ROLES in your module (from Shristi's message):
  Designation ID 85  → dept_admin
  Designation ID 106 → deptadmin_cse
  Designation ID 15  → HOD (CSE)
  Designation ID 45  → academic_user
  Designation ID 56  → coordinator
  Designation ID 57  → co-coordinator
  Designation ID 1   → Professor (Faculty)

Two users needed:
  User 1 (admin_user): your roll-number user → has all 6 dept roles
  User 2 (faculty_user): separate faculty user → has role 1 (Professor)
─────────────────────────────────

CONFIRMED IMPLEMENTED (from your PIM workbook):
  ✅ T-006  Soft delete announcements (is_active field)
  ✅ T-007  Feedback eligibility permission (IsFeedbackEligible)
  ✅ T-009  Role-based permission (IsFacultyStaffOrReadOnly)
  ✅ T-001  StockItem + StockRequest models
  ✅ T-002  StockRequest create API (Frontend)
  ✅ T-003  StockApproval API (Frontend)
  ✅ T-004  StockIssuance API (Frontend)
  ✅ T-008  Feedback status choices + ViewFeedback
  ✅ T-010  Dept info approval workflow design
  ✅ T-011  Timetable (basic - overlap detection STUB)
  ✅ T-012  Constraints applied
  ✅ T-013  Role-based visibility
  ✅ T-014  Notification events extended
  ✅ T-015  Stale code removed
  ✅ T-016  MemberProfile update
  ✅ T-017  Notification system wired

KNOWN DEFECTS (expected Partial/Fail — log these in Defect_Log):
  ⚠️  DEF-001: _has_overlap() is a stub → TC-UC-009-A1, TC-BR-010-I → Partial
  ⚠️  DEF-002: No reject endpoint for dept profile → TC-UC-012-A1 → Partial
"""

import uuid
from datetime import date, timedelta
from django.test import TestCase
from django.contrib.auth.models import User

# ─── IMPORTANT: Change this to match your actual URL prefix ──────────────────
# Run: python manage.py show_urls | grep -i dept
# Examples: "/api/department/", "/department/", "/dept/"
DEPT_URL_PREFIX = "/dep/api/"   # ← UPDATE THIS IF NEEDED
# ─────────────────────────────────────────────────────────────────────────────


def url(path):
    """Helper: builds full URL. e.g. url('announcements/') → '/department/announcements/'"""
    return f"{DEPT_URL_PREFIX.rstrip('/')}/{path.lstrip('/')}"


# ── Import Fusion globals models ──────────────────────────────────────────────
from applications.globals.models import ExtraInfo, HoldsDesignation, Designation

# ── Import Department module models ──────────────────────────────────────────
from applications.department.models import (
    Announcement,
    StockItem,
    StockRequest,
    IssueLog,
    Feedback,
    Timetable,
    DepartmentProfile,
    MemberProfile,
)


class BaseModuleTestCase(TestCase):
    """
    Shared base for ALL Department module tests.
    Inherits Django TestCase → auto transaction rollback between tests.
    """

    @classmethod
    def setUpTestData(cls):

        # ── User 1: Admin/HOD user (your roll number with all 6 dept roles) ──
        cls.admin_user = User.objects.create_user(
            username="2021UCS001", password="test1234"
        )
        ExtraInfo.objects.create(
            user=cls.admin_user,
            id="2021UCS001",
            user_type="student",
        )
        # Assign all 6 department designations
        for desig_id in [85, 106, 15, 45, 56, 57]:
            try:
                desig = Designation.objects.get(id=desig_id)
                HoldsDesignation.objects.get_or_create(
                    user=cls.admin_user,
                    working=cls.admin_user,
                    designation=desig,
                )
            except Designation.DoesNotExist:
                pass  # OK — designation not seeded in test DB

        # ── User 2: Faculty user (separate user, role 1 = Professor) ─────────
        cls.faculty_user = User.objects.create_user(
            username="faculty_test", password="test1234"
        )
        ExtraInfo.objects.create(
            user=cls.faculty_user,
            id="faculty_test",
            user_type="faculty",
        )
        try:
            prof_desig = Designation.objects.get(id=1)
            HoldsDesignation.objects.get_or_create(
                user=cls.faculty_user,
                working=cls.faculty_user,
                designation=prof_desig,
            )
        except Designation.DoesNotExist:
            pass

        # ── User 3: Plain student (no department roles at all) ────────────────
        cls.student_user = User.objects.create_user(
            username="2021UCS999", password="test1234"
        )
        ExtraInfo.objects.create(
            user=cls.student_user,
            id="2021UCS999",
            user_type="student",
        )

        # ── Seed a reusable StockItem for stock-related tests ─────────────────
        cls.stock_item = StockItem.objects.create(
            name="Whiteboard Marker",
            inventory_count=50,
        )

    # ── Login helpers ─────────────────────────────────────────────────────────
    def login_as_hod(self):
        """Login as HOD (same admin_user who has designation 15)."""
        self.client.login(username="2021UCS001", password="test1234")

    def login_as_dept_admin(self):
        """Login as Dept_Admin (same admin_user who has designation 85)."""
        self.client.login(username="2021UCS001", password="test1234")

    def login_as_faculty(self):
        """Login as Faculty (separate user with designation 1 = Professor)."""
        self.client.login(username="faculty_test", password="test1234")

    def login_as_student(self):
        """Login as plain student with no department roles."""
        self.client.login(username="2021UCS999", password="test1234")

    def logout(self):
        self.client.logout()

    # ── Date helpers ──────────────────────────────────────────────────────────
    def future_date(self, days=5):
        return str(date.today() + timedelta(days=days))

    def past_date(self, days=3):
        return str(date.today() - timedelta(days=days))

    def today(self):
        return str(date.today())

    # ── Result recorder (runner.py reads these attributes) ────────────────────
    def _record_result(self, actual, status, evidence=""):
        """
        Sets metadata for the ReportingTestRunner to pick up.
        status must be: "Pass" | "Partial" | "Fail"
        """
        self._actual_result = actual
        self._status = status          # "Pass" / "Partial" / "Fail"
        self._evidence = evidence
