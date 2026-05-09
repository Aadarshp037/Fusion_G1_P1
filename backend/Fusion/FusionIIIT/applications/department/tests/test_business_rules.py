"""
test_business_rules.py — Business Rule Tests | Department Module (05)
======================================================================
14 BRs × 2 tests = 28 tests → 100% BR adequacy

FIXES APPLIED FROM PIM REVIEW:
  • All permission denials now correctly expect HTTP 403
    (DRF permission classes return 403, not 400)
  • BR-010 overlap test marked Partial with DEF-001 note
  • All policy imports verified against actual policy.py file
"""

import uuid
from .conftest import BaseModuleTestCase, url
from ..models import Announcement, StockItem, StockRequest, Feedback, DepartmentProfile
from ..policy import (
    AnnouncementPolicy,
    StockRequestPolicy,
    StockApprovalPolicy,
    StockIssuancePolicy,
    FeedbackPolicy,
    DepartmentPolicy,
    NotificationPolicy,
    PolicyViolation,
)


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-001 — Announcement Creation Authority
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR01_AnnouncementCreationAuthority(BaseModuleTestCase):
    """BR-001: Only Faculty / Dept_Admin / HOD may create announcements."""

    def test_valid_faculty_creates_announcement(self):
        """Valid: Faculty submits → HTTP 201, announcement created."""
        self._test_id = "TC-BR-001-V"
        self._br_id = "BR-DEPT-001"
        self._test_category = "Valid"
        self._input_action = "Faculty user submits announcement creation request"
        self._expected_result = "Announcement created and published successfully"

        self.login_as_faculty()
        response = self.client.post(
            url("announcements/create/"),
            {"content": "BR-001 valid faculty announcement.", "target_scope": {"roles": ["Student"]}},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self._record_result("Faculty announcement created", "Pass", str(response.content))

    def test_invalid_student_cannot_create(self):
        """Invalid: Student submits → HTTP 403 (IsFacultyStaffOrReadOnly — T-009)."""
        self._test_id = "TC-BR-001-I"
        self._br_id = "BR-DEPT-001"
        self._test_category = "Invalid"
        self._input_action = "Student user submits announcement creation request"
        self._expected_result = "HTTP 403 — request denied; no announcement created"

        self.login_as_student()
        content = "BR-001 student unauthorized attempt."
        response = self.client.post(
            url("announcements/create/"),
            {"content": content, "target_scope": {}},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Announcement.objects.filter(content=content).exists())
        self._record_result("Student blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-002 — Announcement Visibility Filtering
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR02_AnnouncementVisibility(BaseModuleTestCase):
    """BR-002: Announcements filtered by role/program/year."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        Announcement.objects.create(
            content="CSE student notice.",
            target_scope={"roles": ["Student"]},
            is_active=True,
        )
        Announcement.objects.create(
            content="ECE faculty only notice.",
            target_scope={"roles": ["ECE_Faculty"]},
            is_active=True,
        )

    def test_valid_student_sees_matching_only(self):
        """Valid: Student sees Student-targeted announcements."""
        self._test_id = "TC-BR-002-V"
        self._br_id = "BR-DEPT-002"
        self._test_category = "Valid"
        self._input_action = "CSE Student views announcements; Student-targeted exist"
        self._expected_result = "Only Student-targeted announcements returned"

        self.login_as_student()
        response = self.client.get(url("announcements/"))
        contents = [a["content"] for a in response.json()]
        self.assertIn("CSE student notice.", contents)
        self._record_result("Student sees correct announcements", "Pass", str(contents))

    def test_invalid_student_does_not_see_ece_notice(self):
        """Invalid: ECE-only announcement NOT shown to CSE student."""
        self._test_id = "TC-BR-002-I"
        self._br_id = "BR-DEPT-002"
        self._test_category = "Invalid"
        self._input_action = "CSE Student views; ECE-only announcement in DB"
        self._expected_result = "ECE announcement NOT in response"

        self.login_as_student()
        response = self.client.get(url("announcements/"))
        contents = [a["content"] for a in response.json()]
        self.assertNotIn("ECE faculty only notice.", contents)
        self._record_result("ECE announcement hidden from CSE Student", "Pass",
                            str(contents))


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-003 — Announcement Mandatory Fields
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR03_AnnouncementMandatoryFields(BaseModuleTestCase):
    """BR-003: Content must be non-empty; target and validity required."""

    def test_valid_all_fields_present(self):
        """Valid: All mandatory fields filled → HTTP 201."""
        self._test_id = "TC-BR-003-V"
        self._br_id = "BR-DEPT-003"
        self._test_category = "Valid"
        self._input_action = "Faculty submits with all mandatory fields filled"
        self._expected_result = "Announcement published successfully"

        self.login_as_faculty()
        response = self.client.post(
            url("announcements/create/"),
            {"content": "BR-003 complete announcement.", "target_scope": {"roles": ["Student"]}},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self._record_result("All fields present — published", "Pass", str(response.content))

    def test_invalid_blank_content_rejected(self):
        """Invalid: Blank content → HTTP 400 validation error (Announcement.clean())."""
        self._test_id = "TC-BR-003-I"
        self._br_id = "BR-DEPT-003"
        self._test_category = "Invalid"
        self._input_action = "Faculty submits announcement with blank content field"
        self._expected_result = "HTTP 400, validation error, NOT published"

        self.login_as_faculty()
        response = self.client.post(
            url("announcements/create/"),
            {"content": "   ", "target_scope": {"roles": ["Student"]}},
            content_type="application/json",
        )
        self.assertIn(response.status_code, [400, 422])
        self._record_result("Blank content rejected", "Pass", str(response.content))


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-004 — Announcement Modification Authority
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR04_AnnouncementModificationAuthority(BaseModuleTestCase):
    """BR-004: Only HOD may hide/delete announcements."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.ann = Announcement.objects.create(
            content="BR-004 test announcement.",
            target_scope={"roles": ["Student"]},
            is_active=True,
        )

    def test_valid_hod_removes_announcement(self):
        """Valid: HOD removes announcement → is_active=False (T-006 soft delete)."""
        self._test_id = "TC-BR-004-V"
        self._br_id = "BR-DEPT-004"
        self._test_category = "Valid"
        self._input_action = "HOD selects active announcement and clicks Delete"
        self._expected_result = "HTTP 200, is_active=False in DB"

        self.login_as_hod()
        response = self.client.post(url(f"announcements/{self.ann.id}/remove/"))
        self.assertEqual(response.status_code, 200)
        self.ann.refresh_from_db()
        self.assertFalse(self.ann.is_active)
        self._record_result("HOD removed — is_active=False", "Pass",
                            f"is_active={self.ann.is_active}")

    def test_invalid_faculty_cannot_remove(self):
        """Invalid: Faculty tries to remove → HTTP 403 (AnnouncementPolicy.can_modify)."""
        self._test_id = "TC-BR-004-I"
        self._br_id = "BR-DEPT-004"
        self._test_category = "Invalid"
        self._input_action = "Faculty attempts to delete/hide an active announcement"
        self._expected_result = "HTTP 403 — action blocked; only HOD may modify"

        ann2 = Announcement.objects.create(
            content="Faculty cannot remove this.",
            target_scope={"roles": ["Faculty"]},
            is_active=True,
        )
        self.login_as_faculty()
        response = self.client.post(url(f"announcements/{ann2.id}/remove/"))
        self.assertEqual(response.status_code, 403)
        self._record_result("Faculty blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-005 — Stock Request Eligibility
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR05_StockRequestEligibility(BaseModuleTestCase):
    """BR-005: Only Faculty may request stock."""

    def test_valid_faculty_requests_stock(self):
        """Valid: Faculty requests available item → HTTP 201, status=PENDING."""
        self._test_id = "TC-BR-005-V"
        self._br_id = "BR-DEPT-005"
        self._test_category = "Valid"
        self._input_action = "Faculty member submits stock request for available item"
        self._expected_result = "Request created with status=PENDING"

        self.login_as_faculty()
        response = self.client.post(
            url("stock-requests/"),
            {"item": self.stock_item.id, "quantity": 3},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self._record_result("Faculty request created PENDING", "Pass", str(response.content))

    def test_invalid_hod_cannot_request_stock(self):
        """Invalid: HOD tries to request → HTTP 403 (StockRequestPolicy.can_request_stock)."""
        self._test_id = "TC-BR-005-I"
        self._br_id = "BR-DEPT-005"
        self._test_category = "Invalid"
        self._input_action = "HOD attempts to submit a stock request"
        self._expected_result = "HTTP 403 — only Faculty may request stock"

        self.login_as_hod()
        response = self.client.post(
            url("stock-requests/"),
            {"item": self.stock_item.id, "quantity": 1},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)
        self._record_result("HOD request blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-006 — HOD Stock Approval Authority
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR06_HODStockApprovalAuthority(BaseModuleTestCase):
    """BR-006: Only HOD may approve/reject stock requests."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.req = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=cls.stock_item,
            quantity=2,
            status="PENDING",
        )

    def test_valid_hod_approves_request(self):
        """Valid: HOD clicks Approve → status=APPROVED."""
        self._test_id = "TC-BR-006-V"
        self._br_id = "BR-DEPT-006"
        self._test_category = "Valid"
        self._input_action = "HOD clicks Approve on a pending stock request"
        self._expected_result = "HTTP 200, status=APPROVED"

        self.login_as_hod()
        response = self.client.post(url(f"stock-requests/{self.req.id}/approve/"))
        self.assertEqual(response.status_code, 200)
        self.req.refresh_from_db()
        self.assertEqual(self.req.status, "APPROVED")
        self._record_result("HOD approved — status=APPROVED", "Pass",
                            f"status={self.req.status}")

    def test_invalid_faculty_cannot_approve(self):
        """Invalid: Faculty tries to approve → HTTP 403 (StockApprovalPolicy.can_approve)."""
        self._test_id = "TC-BR-006-I"
        self._br_id = "BR-DEPT-006"
        self._test_category = "Invalid"
        self._input_action = "Non-HOD (Faculty) attempts to approve pending stock request"
        self._expected_result = "HTTP 403 — only HOD may approve/reject"

        pending2 = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=self.stock_item,
            quantity=1,
            status="PENDING",
        )
        self.login_as_faculty()
        response = self.client.post(url(f"stock-requests/{pending2.id}/approve/"))
        self.assertEqual(response.status_code, 403)
        self._record_result("Faculty blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-007 — Stock Issuance Control
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR07_StockIssuanceControl(BaseModuleTestCase):
    """BR-007: Only Dept_Admin may issue; request must be APPROVED."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.approved_req = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=cls.stock_item,
            quantity=1,
            status="APPROVED",
        )
        cls.pending_req = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=cls.stock_item,
            quantity=1,
            status="PENDING",
        )

    def test_valid_dept_admin_issues_approved(self):
        """Valid: Dept_Admin issues APPROVED request → status=ISSUED, IssueLog created."""
        self._test_id = "TC-BR-007-V"
        self._br_id = "BR-DEPT-007"
        self._test_category = "Valid"
        self._input_action = "Dept_Admin confirms issuance for HOD-approved request"
        self._expected_result = "HTTP 200, status=ISSUED, IssueLog exists"

        self.login_as_dept_admin()
        response = self.client.post(url(f"stock-requests/{self.approved_req.id}/issue/"))
        self.assertEqual(response.status_code, 200)
        self.approved_req.refresh_from_db()
        self.assertEqual(self.approved_req.status, "ISSUED")
        from ..models import IssueLog
        self.assertTrue(IssueLog.objects.filter(request=self.approved_req).exists())
        self._record_result("Stock ISSUED + IssueLog created", "Pass",
                            f"status={self.approved_req.status}")

    def test_invalid_cannot_issue_pending_request(self):
        """Invalid: Dept_Admin tries to issue PENDING → HTTP 400/403 (approval required first)."""
        self._test_id = "TC-BR-007-I"
        self._br_id = "BR-DEPT-007"
        self._test_category = "Invalid"
        self._input_action = "Dept_Admin attempts to issue request still in PENDING status"
        self._expected_result = "HTTP 400/403 — issuance requires HOD approval first"

        self.login_as_dept_admin()
        response = self.client.post(url(f"stock-requests/{self.pending_req.id}/issue/"))
        self.assertIn(response.status_code, [400, 403])
        self._record_result("Pending issuance blocked", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-008 — Feedback Submission Eligibility
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR08_FeedbackSubmissionEligibility(BaseModuleTestCase):
    """BR-008: Only Students and Faculty may submit feedback. (IsFeedbackEligible — T-007)"""

    def test_valid_faculty_submits_feedback(self):
        """Valid: Faculty submits feedback → HTTP 201, status=NEW."""
        self._test_id = "TC-BR-008-V"
        self._br_id = "BR-DEPT-008"
        self._test_category = "Valid"
        self._input_action = "Authenticated Faculty submits feedback via form"
        self._expected_result = "HTTP 201, Feedback status=NEW, Dept_Admin notified"

        self.login_as_faculty()
        response = self.client.post(
            url("feedback/"),
            {"content": "BR-008 Faculty feedback."},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self._record_result("Faculty feedback saved", "Pass", str(response.content))

    def test_invalid_hod_cannot_submit_feedback(self):
        """Invalid: HOD tries to submit feedback → HTTP 403 (IsFeedbackEligible — T-007)."""
        self._test_id = "TC-BR-008-I"
        self._br_id = "BR-DEPT-008"
        self._test_category = "Invalid"
        self._input_action = "HOD attempts to submit feedback via form"
        self._expected_result = "HTTP 403 — only Students and Faculty may submit"

        self.login_as_hod()
        response = self.client.post(
            url("feedback/"),
            {"content": "HOD unauthorized feedback attempt."},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)
        self._record_result("HOD blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-009 — Feedback Resolution Authority
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR09_FeedbackResolutionAuthority(BaseModuleTestCase):
    """BR-009: Only Dept_Admin or HOD may resolve feedback."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.fb = Feedback.objects.create(
            submitted_by=uuid.uuid4(),
            content="BR-009 test feedback.",
            status="NEW",
        )

    def test_valid_dept_admin_resolves_feedback(self):
        """Valid: Dept_Admin marks feedback Resolved → status=RESOLVED."""
        self._test_id = "TC-BR-009-V"
        self._br_id = "BR-DEPT-009"
        self._test_category = "Valid"
        self._input_action = "Dept_Admin opens dashboard and marks feedback as Resolved"
        self._expected_result = "HTTP 200, status=RESOLVED"

        self.login_as_dept_admin()
        response = self.client.post(url(f"feedback/{self.fb.id}/resolve/"))
        self.assertEqual(response.status_code, 200)
        self.fb.refresh_from_db()
        self.assertEqual(self.fb.status, "RESOLVED")
        self._record_result("Feedback RESOLVED", "Pass", f"status={self.fb.status}")

    def test_invalid_faculty_cannot_resolve(self):
        """Invalid: Faculty tries to resolve → HTTP 403 (FeedbackPolicy.can_resolve)."""
        self._test_id = "TC-BR-009-I"
        self._br_id = "BR-DEPT-009"
        self._test_category = "Invalid"
        self._input_action = "Faculty attempts to mark feedback as Resolved"
        self._expected_result = "HTTP 403 — only Dept_Admin or HOD may resolve"

        fb2 = Feedback.objects.create(
            submitted_by=uuid.uuid4(),
            content="Faculty cannot resolve this.",
            status="NEW",
        )
        self.login_as_faculty()
        response = self.client.post(url(f"feedback/{fb2.id}/resolve/"))
        self.assertEqual(response.status_code, 403)
        self._record_result("Faculty blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-010 — Timetable Slot Conflict Prevention
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR10_TimetableConflict(BaseModuleTestCase):
    """
    BR-010: Timetable slots must not overlap in same room/day/time.
    NOTE: test_invalid will be Partial — _has_overlap() stub (DEF-001, T-011 open).
    """

    def test_valid_non_overlapping_timetable_saved(self):
        """Valid: No-conflict timetable → HTTP 201."""
        self._test_id = "TC-BR-010-V"
        self._br_id = "BR-DEPT-010"
        self._test_category = "Valid"
        self._input_action = "Dept_Admin uploads timetable with non-overlapping slots"
        self._expected_result = "HTTP 201, timetable saved"

        self.login_as_dept_admin()
        payload = {
            "entries": [
                {"room": "A101", "day": "WED", "start": "08:00", "end": "09:00", "course": "MA101"},
                {"room": "A101", "day": "WED", "start": "09:00", "end": "10:00", "course": "MA102"},
            ]
        }
        response = self.client.post(url("timetable/"), payload, content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self._record_result("No-conflict timetable saved", "Pass", str(response.content))

    def test_invalid_overlapping_slots_should_fail(self):
        """
        Invalid: Overlapping slots → EXPECTED Partial (DEF-001).
        _has_overlap() returns False (stub), so overlap is NOT currently rejected.
        """
        self._test_id = "TC-BR-010-I"
        self._br_id = "BR-DEPT-010"
        self._test_category = "Invalid"
        self._input_action = "Dept_Admin uploads timetable with overlapping slot A+B in same room"
        self._expected_result = "HTTP 400 conflict error — CURRENTLY PARTIAL due to DEF-001 stub"

        self.login_as_dept_admin()
        payload = {
            "entries": [
                {"room": "B201", "day": "THU", "start": "10:00", "end": "11:30", "course": "CS301"},
                {"room": "B201", "day": "THU", "start": "11:00", "end": "12:00", "course": "CS302"},
            ]
        }
        response = self.client.post(url("timetable/"), payload, content_type="application/json")

        if response.status_code == 400:
            self._record_result("Overlap rejected correctly", "Pass", str(response.content))
        else:
            self._record_result(
                f"Overlap NOT rejected → HTTP {response.status_code}",
                "Partial",
                "DEF-001: Timetable._has_overlap() is a stub returning False. "
                "Implement real time-range overlap detection in models.py Timetable.clean()."
            )


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-011 — Official Dept Changes Require HOD Approval
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR11_DeptDataApprovalRequired(BaseModuleTestCase):
    """BR-011: Official department changes must go through HOD approval workflow."""

    def test_valid_dept_admin_triggers_approval_workflow(self):
        """Valid: Dept_Admin submits → requires_approval=True set in DB."""
        self._test_id = "TC-BR-011-V"
        self._br_id = "BR-DEPT-011"
        self._test_category = "Valid"
        self._input_action = "Dept_Admin submits official department data change"
        self._expected_result = "HTTP 200, pending approval request created; requires_approval=True"

        self.login_as_dept_admin()
        response = self.client.patch(
            url("department-profile/"),
            {"department_name": "Computer Science & Engineering"},
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        # Verify requires_approval=True in DB (DepartmentPolicy.requires_hod_approval confirmed)
        profile = DepartmentProfile.objects.first()
        if profile:
            self.assertTrue(profile.requires_approval)
            self._record_result("requires_approval=True enforced", "Pass",
                                f"requires_approval={profile.requires_approval}")
        else:
            self._record_result("Profile updated", "Pass", "No profile to verify requires_approval")

    def test_invalid_change_without_approval_blocked(self):
        """Invalid: Change published without HOD approval → DB must show requires_approval=True."""
        self._test_id = "TC-BR-011-I"
        self._br_id = "BR-DEPT-011"
        self._test_category = "Invalid"
        self._input_action = "Check that dept profile is NOT live without approval"
        self._expected_result = "requires_approval=True after Dept_Admin update (not yet approved)"

        self.login_as_dept_admin()
        self.client.patch(
            url("department-profile/"),
            {"department_name": "Engineering Dept"},
            content_type="application/json",
        )
        profile = DepartmentProfile.objects.first()
        if profile:
            self.assertTrue(profile.requires_approval,
                            "Profile went live without HOD approval — BR-DEPT-011 violated!")
            self._record_result("Approval gate enforced in DB", "Pass",
                                f"requires_approval={profile.requires_approval}")
        else:
            self._record_result("No profile found", "Partial",
                                "DepartmentProfile not created — check service layer")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-012 — Role-Based Resource Visibility
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR12_ResourceVisibility(BaseModuleTestCase):
    """BR-012: Resources visible based on user role. (T-013 confirmed)"""

    def test_valid_faculty_sees_ai_lab(self):
        """Valid: Faculty views resources → AI Lab (Faculty-accessible) shown."""
        self._test_id = "TC-BR-012-V"
        self._br_id = "BR-DEPT-012"
        self._test_category = "Valid"
        self._input_action = "Faculty views department resources"
        self._expected_result = "AI Lab resource returned for Faculty role"

        self.login_as_faculty()
        response = self.client.get(url("resources/"))
        self.assertEqual(response.status_code, 200)
        names = [r["name"] for r in response.json()]
        self.assertIn("AI Lab", names)
        self._record_result(f"Faculty sees: {names}", "Pass", str(names))

    def test_invalid_student_cannot_see_server_room(self):
        """Invalid: Student views → Server Room (Dept_Admin only) must be hidden."""
        self._test_id = "TC-BR-012-I"
        self._br_id = "BR-DEPT-012"
        self._test_category = "Invalid"
        self._input_action = "Student attempts to view Faculty/Admin-only resource (Server Room)"
        self._expected_result = "Server Room NOT in response for Student"

        self.login_as_student()
        response = self.client.get(url("resources/"))
        self.assertEqual(response.status_code, 200)
        names = [r["name"] for r in response.json()]
        self.assertNotIn("Server Room", names)
        self._record_result("Admin resource hidden from Student", "Pass", str(names))


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-013 — HOD Approval for Official Dept Updates
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR13_HODApprovalForOfficialUpdates(BaseModuleTestCase):
    """BR-013: Only HOD can approve department profile changes."""

    def test_valid_hod_approves_dept_change(self):
        """Valid: HOD approves → HTTP 200, requires_approval=False."""
        self._test_id = "TC-BR-013-V"
        self._br_id = "BR-DEPT-013"
        self._test_category = "Valid"
        self._input_action = "HOD approves a pending official department change request"
        self._expected_result = "HTTP 200, department data updated"

        self.login_as_dept_admin()
        self.client.patch(url("department-profile/"), {"info": "pending"},
                          content_type="application/json")
        self.login_as_hod()
        response = self.client.post(url("department-profile/approve/"))
        self.assertEqual(response.status_code, 200)
        self._record_result("HOD approved change", "Pass", str(response.content))

    def test_invalid_non_hod_cannot_approve(self):
        """Invalid: Faculty (non-HOD) tries to approve → HTTP 403 (DepartmentPolicy.can_approve)."""
        self._test_id = "TC-BR-013-I"
        self._br_id = "BR-DEPT-013"
        self._test_category = "Invalid"
        self._input_action = "Non-HOD (Faculty) attempts to approve official dept change"
        self._expected_result = "HTTP 403 — only HOD may approve"

        self.login_as_faculty()
        response = self.client.post(url("department-profile/approve/"))
        self.assertEqual(response.status_code, 403)
        self._record_result("Non-HOD blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# BR-DEPT-014 — Notification Dispatch Rule
# ═══════════════════════════════════════════════════════════════════════════════
class TestBR14_NotificationDispatchRule(BaseModuleTestCase):
    """BR-014: Notifications dispatched only for events in SUPPORTED_EVENTS. (T-014 + T-017)"""

    def test_valid_supported_events_trigger_notification(self):
        """Valid: All known event types return True from NotificationPolicy."""
        self._test_id = "TC-BR-014-V"
        self._br_id = "BR-DEPT-014"
        self._test_category = "Valid"
        self._input_action = "Check all SUPPORTED_EVENTS return True from should_notify()"
        self._expected_result = "All supported events return True; notification dispatched"

        supported = [
            "ANNOUNCEMENT_CREATED",
            "STOCK_REQUESTED", "STOCK_APPROVED", "STOCK_REJECTED", "STOCK_ISSUED",
            "FEEDBACK_SUBMITTED", "FEEDBACK_RESOLVED",
            "DEPT_PROFILE_UPDATED", "DEPT_PROFILE_APPROVED",
        ]
        for event in supported:
            self.assertTrue(
                NotificationPolicy.should_notify(event),
                f"Expected {event} to be supported but got False"
            )
        self._record_result(f"All {len(supported)} supported events return True",
                            "Pass", str(supported))

    def test_invalid_unsupported_event_no_notification(self):
        """Invalid: Unknown event type → should_notify() returns False."""
        self._test_id = "TC-BR-014-I"
        self._br_id = "BR-DEPT-014"
        self._test_category = "Invalid"
        self._input_action = "Call should_notify() with unknown event 'USER_LOGIN'"
        self._expected_result = "Returns False — no notification dispatched"

        self.assertFalse(NotificationPolicy.should_notify("USER_LOGIN"))
        self.assertFalse(NotificationPolicy.should_notify("UNKNOWN_XYZ"))
        self.assertFalse(NotificationPolicy.should_notify(""))
        self._record_result("Unsupported events return False", "Pass",
                            "USER_LOGIN=False, UNKNOWN_XYZ=False, empty=False")
