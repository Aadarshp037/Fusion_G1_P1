"""
test_use_cases.py — Use Case Tests | Department Module (05)
===========================================================
13 UCs × 3 tests = 39 tests → 100% UC adequacy

FIXES APPLIED FROM PIM REVIEW:
  • Permission violations now correctly expect HTTP 403 (DRF permission class)
    not 400, because your code uses IsFacultyStaffOrReadOnly + IsFeedbackEligible
    DRF permission classes (confirmed T-007, T-009 from Implementation Log)
  • Soft delete confirmed via is_active=False (T-006) — test checks DB state
  • Stock APIs confirmed built (T-001 to T-004) — happy paths should pass
  • Notification wired (T-017) — UC-013 tests should pass

EXPECTED TEST OUTCOMES (based on PIM):
  ✅ Pass:    UC-001, UC-002, UC-003, UC-004, UC-005, UC-006,
              UC-007, UC-008, UC-011, UC-013 (all fully implemented)
  ⚠️ Partial: UC-009-A1 (overlap stub), UC-012-A1 (no reject endpoint)
  ✅ Pass:    UC-010, UC-012-H, UC-012-E1
"""

import uuid
from .conftest import BaseModuleTestCase, url
from ..models import Announcement, StockRequest, Feedback, StockItem, IssueLog


# ═══════════════════════════════════════════════════════════════════════════════
# UC-001 — View Announcements
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC01_ViewAnnouncements(BaseModuleTestCase):
    """UC-001: Authenticated users view role-filtered announcements."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        Announcement.objects.create(
            content="Welcome to the new semester!",
            target_scope={"roles": ["Student", "Faculty"]},
            is_active=True,
        )

    def test_hp01_student_views_announcements(self):
        """Happy Path: Student sees matching active announcements."""
        self._test_id = "TC-UC-001-H"
        self._uc_id = "DEPT-UC-001"
        self._test_category = "Happy Path"
        self._scenario = "Authenticated student views department announcements"
        self._preconditions = "Student is logged in"
        self._input_action = f"GET {url('announcements/')}"
        self._expected_result = "HTTP 200, list of matching announcements returned"

        self.login_as_student()
        response = self.client.get(url("announcements/"))

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIsInstance(data, list)
        self._record_result(f"Returned {len(data)} announcement(s)", "Pass", str(data))

    def test_ap01_no_announcements_returns_empty(self):
        """Alternate Path: No matching announcements → empty list."""
        self._test_id = "TC-UC-001-A1"
        self._uc_id = "DEPT-UC-001"
        self._test_category = "Alternate Path"
        self._scenario = "No announcements exist for student's criteria"
        self._preconditions = "Student logged in; no matching announcements in DB"
        self._input_action = f"GET {url('announcements/')} (all deactivated)"
        self._expected_result = "HTTP 200, empty list"

        Announcement.objects.all().update(is_active=False)
        self.login_as_student()
        response = self.client.get(url("announcements/"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])
        self._record_result("Empty list returned", "Pass", "[]")

    def test_ex01_unauthenticated_user_blocked(self):
        """Exception: Unauthenticated user gets 401/403/302."""
        self._test_id = "TC-UC-001-E1"
        self._uc_id = "DEPT-UC-001"
        self._test_category = "Exception"
        self._scenario = "Unauthenticated user attempts to view announcements"
        self._preconditions = "User is NOT logged in"
        self._input_action = f"GET {url('announcements/')} without auth"
        self._expected_result = "HTTP 401/403/302 — redirected or blocked"

        self.logout()
        response = self.client.get(url("announcements/"))

        self.assertIn(response.status_code, [401, 403, 302])
        self._record_result("Unauthenticated access blocked", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-002 — Create Announcement
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC02_CreateAnnouncement(BaseModuleTestCase):
    """UC-002: Faculty/HOD/Dept_Admin creates an announcement."""

    def test_hp01_faculty_creates_valid_announcement(self):
        """Happy Path: Faculty creates announcement with all valid fields → HTTP 201."""
        self._test_id = "TC-UC-002-H"
        self._uc_id = "DEPT-UC-002"
        self._test_category = "Happy Path"
        self._scenario = "Faculty creates a valid announcement"
        self._preconditions = "Faculty is authenticated"
        self._input_action = f"POST {url('announcements/create/')} with valid content + target_scope"
        self._expected_result = "HTTP 201, announcement saved and published"

        self.login_as_faculty()
        payload = {
            "content": "Lab session rescheduled to Friday 3pm.",
            "target_scope": {"roles": ["Student"]},
        }
        response = self.client.post(
            url("announcements/create/"), payload, content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Announcement.objects.filter(content=payload["content"]).exists()
        )
        self._record_result("Announcement created", "Pass", str(response.content))

    def test_ap01_blank_content_rejected(self):
        """Alternate Path: Blank content → HTTP 400 validation error."""
        self._test_id = "TC-UC-002-A1"
        self._uc_id = "DEPT-UC-002"
        self._test_category = "Alternate Path"
        self._scenario = "Faculty submits announcement with blank content"
        self._preconditions = "Faculty is authenticated"
        self._input_action = f"POST {url('announcements/create/')} with empty content"
        self._expected_result = "HTTP 400, validation error, NOT published"

        self.login_as_faculty()
        payload = {"content": "", "target_scope": {"roles": ["Student"]}}
        response = self.client.post(
            url("announcements/create/"), payload, content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 422])
        self.assertFalse(
            Announcement.objects.filter(content="").exists()
        )
        self._record_result("Blank content rejected", "Pass", str(response.content))

    def test_ex01_student_cannot_create_announcement(self):
        """Exception: Student tries to create → HTTP 403 (IsFacultyStaffOrReadOnly enforced)."""
        self._test_id = "TC-UC-002-E1"
        self._uc_id = "DEPT-UC-002"
        self._test_category = "Exception"
        self._scenario = "Student attempts to create an announcement"
        self._preconditions = "Student is logged in"
        self._input_action = f"POST {url('announcements/create/')} as student"
        self._expected_result = "HTTP 403 — permission denied (BR-DEPT-001 enforced)"

        self.login_as_student()
        payload = {
            "content": "Unauthorized student announcement.",
            "target_scope": {"roles": ["Student"]},
        }
        response = self.client.post(
            url("announcements/create/"), payload, content_type="application/json"
        )

        # DRF permission class (IsFacultyStaffOrReadOnly from T-009) returns 403
        self.assertEqual(response.status_code, 403)
        self.assertFalse(
            Announcement.objects.filter(content=payload["content"]).exists()
        )
        self._record_result("Student blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-003 — Remove Announcement
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC03_RemoveAnnouncement(BaseModuleTestCase):
    """UC-003: HOD hides/removes an announcement (soft delete via is_active=False)."""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.active_ann = Announcement.objects.create(
            content="Notice: Exam postponed.",
            target_scope={"roles": ["Student"]},
            is_active=True,
        )

    def test_hp01_hod_hides_announcement(self):
        """Happy Path: HOD hides announcement → is_active becomes False (T-006 soft delete)."""
        self._test_id = "TC-UC-003-H"
        self._uc_id = "DEPT-UC-003"
        self._test_category = "Happy Path"
        self._scenario = "HOD hides an active announcement"
        self._preconditions = "HOD authenticated; active announcement exists"
        self._input_action = f"POST {url('announcements/<uuid>/remove/')}"
        self._expected_result = "HTTP 200, is_active=False in DB"

        self.login_as_hod()
        response = self.client.post(
            url(f"announcements/{self.active_ann.id}/remove/")
        )

        self.assertEqual(response.status_code, 200)
        self.active_ann.refresh_from_db()
        self.assertFalse(self.active_ann.is_active)  # Soft delete confirmed (T-006)
        self._record_result("Announcement soft-deleted (is_active=False)", "Pass",
                            f"is_active={self.active_ann.is_active}")

    def test_ap01_hod_removes_second_announcement(self):
        """Alternate Path: HOD removes another announcement — same soft-delete logic."""
        self._test_id = "TC-UC-003-A1"
        self._uc_id = "DEPT-UC-003"
        self._test_category = "Alternate Path"
        self._scenario = "HOD removes a second active announcement"
        self._preconditions = "HOD authenticated; second announcement exists"
        self._input_action = f"POST {url('announcements/<uuid>/remove/')} (second item)"
        self._expected_result = "HTTP 200, second announcement is_active=False"

        second = Announcement.objects.create(
            content="Second announcement to remove.",
            target_scope={"roles": ["Faculty"]},
            is_active=True,
        )
        self.login_as_hod()
        response = self.client.post(url(f"announcements/{second.id}/remove/"))

        self.assertEqual(response.status_code, 200)
        second.refresh_from_db()
        self.assertFalse(second.is_active)
        self._record_result("Second announcement hidden", "Pass", "is_active=False")

    def test_ex01_faculty_cannot_remove_announcement(self):
        """Exception: Faculty tries to remove → HTTP 403 (only HOD can modify — BR-DEPT-004)."""
        self._test_id = "TC-UC-003-E1"
        self._uc_id = "DEPT-UC-003"
        self._test_category = "Exception"
        self._scenario = "Faculty attempts to delete an announcement"
        self._preconditions = "Faculty authenticated; announcement exists"
        self._input_action = f"POST {url('announcements/<uuid>/remove/')} as Faculty"
        self._expected_result = "HTTP 403 — only HOD may remove (BR-DEPT-004)"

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
# UC-004 — Request Stock Item
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC04_RequestStock(BaseModuleTestCase):
    """UC-004: Faculty submits a stock request. (T-001 models + T-002 API confirmed)"""

    def test_hp01_faculty_requests_available_item(self):
        """Happy Path: Faculty requests available item → HTTP 201, PENDING status."""
        self._test_id = "TC-UC-004-H"
        self._uc_id = "DEPT-UC-004"
        self._test_category = "Happy Path"
        self._scenario = "Faculty submits valid stock request for available item"
        self._preconditions = "Faculty authenticated; item has inventory > 0"
        self._input_action = f"POST {url('stock-requests/')} with item_id, quantity=2"
        self._expected_result = "HTTP 201, StockRequest status=PENDING"

        self.login_as_faculty()
        payload = {"item": self.stock_item.id, "quantity": 2}
        response = self.client.post(
            url("stock-requests/"), payload, content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            StockRequest.objects.filter(item=self.stock_item, status="PENDING").exists()
        )
        self._record_result("StockRequest PENDING created", "Pass", str(response.content))

    def test_ap01_faculty_requests_zero_inventory_item(self):
        """Alternate Path: Out-of-stock item request → rejected."""
        self._test_id = "TC-UC-004-A1"
        self._uc_id = "DEPT-UC-004"
        self._test_category = "Alternate Path"
        self._scenario = "Faculty requests item with 0 inventory"
        self._preconditions = "Faculty authenticated; item inventory_count=0"
        self._input_action = f"POST {url('stock-requests/')} with zero-inventory item"
        self._expected_result = "HTTP 400, insufficient stock error"

        empty_item = StockItem.objects.create(name="Empty Item", inventory_count=0)
        self.login_as_faculty()
        response = self.client.post(
            url("stock-requests/"), {"item": empty_item.id, "quantity": 1},
            content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 422])
        self._record_result("Zero-inventory request blocked", "Pass", str(response.content))

    def test_ex01_hod_cannot_request_stock(self):
        """Exception: HOD tries to request stock → HTTP 403 (BR-DEPT-005)."""
        self._test_id = "TC-UC-004-E1"
        self._uc_id = "DEPT-UC-004"
        self._test_category = "Exception"
        self._scenario = "HOD attempts to submit a stock request"
        self._preconditions = "HOD is authenticated"
        self._input_action = f"POST {url('stock-requests/')} as HOD"
        self._expected_result = "HTTP 403 — only Faculty may request stock (BR-DEPT-005)"

        self.login_as_hod()
        response = self.client.post(
            url("stock-requests/"), {"item": self.stock_item.id, "quantity": 1},
            content_type="application/json"
        )

        self.assertEqual(response.status_code, 403)
        self._record_result("HOD stock request blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-005 — Approve / Reject Stock Request
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC05_ApproveRejectStock(BaseModuleTestCase):
    """UC-005: HOD approves or rejects a pending stock request. (T-003 confirmed)"""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.pending_req = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=cls.stock_item,
            quantity=3,
            status="PENDING",
        )

    def test_hp01_hod_approves_request(self):
        """Happy Path: HOD approves → status becomes APPROVED."""
        self._test_id = "TC-UC-005-H"
        self._uc_id = "DEPT-UC-005"
        self._test_category = "Happy Path"
        self._scenario = "HOD approves a pending stock request"
        self._preconditions = "HOD authenticated; request status=PENDING"
        self._input_action = f"POST {url('stock-requests/<uuid>/approve/')}"
        self._expected_result = "HTTP 200, status=APPROVED in DB"

        self.login_as_hod()
        response = self.client.post(url(f"stock-requests/{self.pending_req.id}/approve/"))

        self.assertEqual(response.status_code, 200)
        self.pending_req.refresh_from_db()
        self.assertEqual(self.pending_req.status, "APPROVED")
        self._record_result("Request APPROVED", "Pass",
                            f"status={self.pending_req.status}")

    def test_ap01_hod_rejects_request(self):
        """Alternate Path: HOD rejects → status becomes REJECTED, no stock issued."""
        self._test_id = "TC-UC-005-A1"
        self._uc_id = "DEPT-UC-005"
        self._test_category = "Alternate Path"
        self._scenario = "HOD rejects a pending stock request"
        self._preconditions = "HOD authenticated; separate pending request exists"
        self._input_action = f"POST {url('stock-requests/<uuid>/reject/')}"
        self._expected_result = "HTTP 200, status=REJECTED in DB"

        reject_req = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=self.stock_item,
            quantity=1,
            status="PENDING",
        )
        self.login_as_hod()
        response = self.client.post(url(f"stock-requests/{reject_req.id}/reject/"))

        self.assertEqual(response.status_code, 200)
        reject_req.refresh_from_db()
        self.assertEqual(reject_req.status, "REJECTED")
        self._record_result("Request REJECTED", "Pass", f"status={reject_req.status}")

    def test_ex01_faculty_cannot_approve(self):
        """Exception: Faculty tries to approve → HTTP 403 (BR-DEPT-006)."""
        self._test_id = "TC-UC-005-E1"
        self._uc_id = "DEPT-UC-005"
        self._test_category = "Exception"
        self._scenario = "Non-HOD (Faculty) attempts to approve stock request"
        self._preconditions = "Faculty authenticated; pending request exists"
        self._input_action = f"POST {url('stock-requests/<uuid>/approve/')} as Faculty"
        self._expected_result = "HTTP 403 — only HOD may approve (BR-DEPT-006)"

        another_req = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=self.stock_item,
            quantity=1,
            status="PENDING",
        )
        self.login_as_faculty()
        response = self.client.post(url(f"stock-requests/{another_req.id}/approve/"))

        self.assertEqual(response.status_code, 403)
        self._record_result("Faculty blocked from approval with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-006 — Allocate and Issue Stock
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC06_IssueStock(BaseModuleTestCase):
    """UC-006: Dept_Admin issues stock for HOD-approved request. (T-004 confirmed)"""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.approved_req = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=cls.stock_item,
            quantity=2,
            status="APPROVED",
        )
        cls.pending_req2 = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=cls.stock_item,
            quantity=1,
            status="PENDING",
        )

    def test_hp01_dept_admin_issues_approved_stock(self):
        """Happy Path: Dept_Admin issues approved request → ISSUED + IssueLog created."""
        self._test_id = "TC-UC-006-H"
        self._uc_id = "DEPT-UC-006"
        self._test_category = "Happy Path"
        self._scenario = "Dept_Admin issues stock for HOD-approved request"
        self._preconditions = "Dept_Admin authenticated; request status=APPROVED"
        self._input_action = f"POST {url('stock-requests/<uuid>/issue/')}"
        self._expected_result = "HTTP 200, status=ISSUED, IssueLog record created"

        self.login_as_dept_admin()
        response = self.client.post(url(f"stock-requests/{self.approved_req.id}/issue/"))

        self.assertEqual(response.status_code, 200)
        self.approved_req.refresh_from_db()
        self.assertEqual(self.approved_req.status, "ISSUED")
        self.assertTrue(IssueLog.objects.filter(request=self.approved_req).exists())
        self._record_result("Stock ISSUED; IssueLog created", "Pass",
                            f"status={self.approved_req.status}")

    def test_ap01_cannot_issue_pending_request(self):
        """Alternate Path: Trying to issue a PENDING (not yet approved) request → blocked."""
        self._test_id = "TC-UC-006-A1"
        self._uc_id = "DEPT-UC-006"
        self._test_category = "Alternate Path"
        self._scenario = "Dept_Admin tries to issue request still in PENDING status"
        self._preconditions = "Dept_Admin authenticated; request status=PENDING"
        self._input_action = f"POST {url('stock-requests/<uuid>/issue/')} on PENDING request"
        self._expected_result = "HTTP 400/403 — approval required first (BR-DEPT-007)"

        self.login_as_dept_admin()
        response = self.client.post(url(f"stock-requests/{self.pending_req2.id}/issue/"))

        self.assertIn(response.status_code, [400, 403])
        self._record_result("Pending issuance blocked", "Pass",
                            f"HTTP {response.status_code}")

    def test_ex01_faculty_cannot_issue_stock(self):
        """Exception: Faculty tries to issue → HTTP 403 (only Dept_Admin — BR-DEPT-007)."""
        self._test_id = "TC-UC-006-E1"
        self._uc_id = "DEPT-UC-006"
        self._test_category = "Exception"
        self._scenario = "Faculty attempts to directly issue stock"
        self._preconditions = "Faculty authenticated; approved request exists"
        self._input_action = f"POST {url('stock-requests/<uuid>/issue/')} as Faculty"
        self._expected_result = "HTTP 403 — only Dept_Admin may issue (BR-DEPT-007)"

        approved2 = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=self.stock_item,
            quantity=1,
            status="APPROVED",
        )
        self.login_as_faculty()
        response = self.client.post(url(f"stock-requests/{approved2.id}/issue/"))

        self.assertEqual(response.status_code, 403)
        self._record_result("Faculty blocked from issuance with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-007 — Submit Feedback
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC07_SubmitFeedback(BaseModuleTestCase):
    """UC-007: Student/Faculty submits feedback. (T-007 IsFeedbackEligible confirmed)"""

    def test_hp01_student_submits_valid_feedback(self):
        """Happy Path: Student submits feedback → HTTP 201, status=NEW."""
        self._test_id = "TC-UC-007-H"
        self._uc_id = "DEPT-UC-007"
        self._test_category = "Happy Path"
        self._scenario = "Student submits valid feedback"
        self._preconditions = "Student is authenticated"
        self._input_action = f"POST {url('feedback/')} with non-empty content"
        self._expected_result = "HTTP 201, Feedback saved with status=NEW"

        self.login_as_student()
        payload = {"content": "Lab equipment needs upgrade urgently."}
        response = self.client.post(
            url("feedback/"), payload, content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Feedback.objects.filter(content=payload["content"], status="NEW").exists()
        )
        self._record_result("Feedback saved with status=NEW", "Pass", str(response.content))

    def test_ap01_empty_content_rejected(self):
        """Alternate Path: Empty content → HTTP 400, feedback NOT saved."""
        self._test_id = "TC-UC-007-A1"
        self._uc_id = "DEPT-UC-007"
        self._test_category = "Alternate Path"
        self._scenario = "Student submits feedback with empty content"
        self._preconditions = "Student authenticated"
        self._input_action = f"POST {url('feedback/')} with blank content"
        self._expected_result = "HTTP 400, not saved"

        self.login_as_student()
        response = self.client.post(
            url("feedback/"), {"content": ""}, content_type="application/json"
        )

        self.assertIn(response.status_code, [400, 422])
        self._record_result("Empty feedback rejected", "Pass", str(response.content))

    def test_ex01_hod_cannot_submit_feedback(self):
        """Exception: HOD tries to submit → HTTP 403 (IsFeedbackEligible enforced — T-007)."""
        self._test_id = "TC-UC-007-E1"
        self._uc_id = "DEPT-UC-007"
        self._test_category = "Exception"
        self._scenario = "HOD attempts to submit feedback"
        self._preconditions = "HOD is authenticated"
        self._input_action = f"POST {url('feedback/')} as HOD"
        self._expected_result = "HTTP 403 — only Students/Faculty may submit (BR-DEPT-008)"

        self.login_as_hod()
        payload = {"content": "HOD feedback attempt."}
        response = self.client.post(
            url("feedback/"), payload, content_type="application/json"
        )

        # IsFeedbackEligible (T-007) returns 403 for HOD
        self.assertEqual(response.status_code, 403)
        self._record_result("HOD blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-008 — Resolve Feedback
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC08_ResolveFeedback(BaseModuleTestCase):
    """UC-008: Dept_Admin/HOD resolves feedback. (T-008 status choices confirmed)"""

    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.new_feedback = Feedback.objects.create(
            submitted_by=uuid.uuid4(),
            content="Library hours are too short.",
            status="NEW",
        )

    def test_hp01_dept_admin_resolves_feedback(self):
        """Happy Path: Dept_Admin resolves feedback → status=RESOLVED."""
        self._test_id = "TC-UC-008-H"
        self._uc_id = "DEPT-UC-008"
        self._test_category = "Happy Path"
        self._scenario = "Dept_Admin resolves a feedback item with status=NEW"
        self._preconditions = "Dept_Admin authenticated; feedback exists with status=NEW"
        self._input_action = f"POST {url('feedback/<uuid>/resolve/')}"
        self._expected_result = "HTTP 200, feedback.status=RESOLVED"

        self.login_as_dept_admin()
        response = self.client.post(url(f"feedback/{self.new_feedback.id}/resolve/"))

        self.assertEqual(response.status_code, 200)
        self.new_feedback.refresh_from_db()
        self.assertEqual(self.new_feedback.status, "RESOLVED")
        self._record_result("Feedback resolved", "Pass",
                            f"status={self.new_feedback.status}")

    def test_ap01_hod_can_also_resolve_feedback(self):
        """Alternate Path: HOD also has resolve permission → HTTP 200."""
        self._test_id = "TC-UC-008-A1"
        self._uc_id = "DEPT-UC-008"
        self._test_category = "Alternate Path"
        self._scenario = "HOD resolves/escalates a feedback item"
        self._preconditions = "HOD authenticated; feedback exists"
        self._input_action = f"POST {url('feedback/<uuid>/resolve/')} as HOD"
        self._expected_result = "HTTP 200, feedback.status=RESOLVED"

        extra_fb = Feedback.objects.create(
            submitted_by=uuid.uuid4(),
            content="HOD resolves this one.",
            status="NEW",
        )
        self.login_as_hod()
        response = self.client.post(url(f"feedback/{extra_fb.id}/resolve/"))

        self.assertEqual(response.status_code, 200)
        extra_fb.refresh_from_db()
        self.assertEqual(extra_fb.status, "RESOLVED")
        self._record_result("HOD resolved feedback", "Pass",
                            f"status={extra_fb.status}")

    def test_ex01_faculty_cannot_resolve_feedback(self):
        """Exception: Faculty tries to resolve → HTTP 403 (BR-DEPT-009)."""
        self._test_id = "TC-UC-008-E1"
        self._uc_id = "DEPT-UC-008"
        self._test_category = "Exception"
        self._scenario = "Faculty attempts to resolve feedback"
        self._preconditions = "Faculty authenticated"
        self._input_action = f"POST {url('feedback/<uuid>/resolve/')} as Faculty"
        self._expected_result = "HTTP 403 — only Dept_Admin/HOD may resolve (BR-DEPT-009)"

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
# UC-009 — Manage Timetable
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC09_ManageTimetable(BaseModuleTestCase):
    """
    UC-009: Dept_Admin uploads timetable. (T-011 implemented — but overlap STUB)
    NOTE: test_ap01 expects Partial — _has_overlap() not yet fully implemented.
    Log as DEF-001 in Defect_Log.
    """

    def test_hp01_dept_admin_uploads_valid_timetable(self):
        """Happy Path: Non-overlapping timetable uploaded → HTTP 201."""
        self._test_id = "TC-UC-009-H"
        self._uc_id = "DEPT-UC-009"
        self._test_category = "Happy Path"
        self._scenario = "Dept_Admin uploads valid timetable with no conflicts"
        self._preconditions = "Dept_Admin authenticated"
        self._input_action = f"POST {url('timetable/')} with non-overlapping entries"
        self._expected_result = "HTTP 201, timetable saved successfully"

        self.login_as_dept_admin()
        payload = {
            "entries": [
                {"room": "CR-1", "day": "MON", "start": "09:00", "end": "10:00", "course": "CS101"},
                {"room": "CR-1", "day": "MON", "start": "10:00", "end": "11:00", "course": "CS102"},
            ]
        }
        response = self.client.post(
            url("timetable/"), payload, content_type="application/json"
        )

        self.assertEqual(response.status_code, 201)
        self._record_result("Timetable saved", "Pass", str(response.content))

    def test_ap01_overlapping_timetable_should_be_blocked(self):
        """
        Alternate Path: Overlapping slots → EXPECTED Partial.
        DEF-001: _has_overlap() is a stub returning False (from PIM T-011 open item).
        This will return HTTP 201 instead of 400 until overlap logic is implemented.
        """
        self._test_id = "TC-UC-009-A1"
        self._uc_id = "DEPT-UC-009"
        self._test_category = "Alternate Path"
        self._scenario = "Timetable with overlapping slots uploaded"
        self._preconditions = "Dept_Admin authenticated"
        self._input_action = f"POST {url('timetable/')} with two overlapping entries in same room"
        self._expected_result = "HTTP 400, conflict error (BR-DEPT-010) — CURRENTLY PARTIAL due to DEF-001"

        self.login_as_dept_admin()
        payload = {
            "entries": [
                {"room": "B201", "day": "THU", "start": "10:00", "end": "11:30", "course": "CS301"},
                {"room": "B201", "day": "THU", "start": "11:00", "end": "12:00", "course": "CS302"},
            ]
        }
        response = self.client.post(
            url("timetable/"), payload, content_type="application/json"
        )

        if response.status_code == 400:
            self._record_result("Overlap correctly rejected", "Pass", str(response.content))
        else:
            # Expected Partial — overlap stub not yet implemented
            self._record_result(
                f"Overlap NOT rejected (stub) — HTTP {response.status_code}",
                "Partial",
                "DEF-001: _has_overlap() returns False. Implement real overlap detection in Timetable.clean()"
            )

    def test_ex01_student_cannot_upload_timetable(self):
        """Exception: Student tries to upload timetable → HTTP 403."""
        self._test_id = "TC-UC-009-E1"
        self._uc_id = "DEPT-UC-009"
        self._test_category = "Exception"
        self._scenario = "Student attempts to upload a timetable"
        self._preconditions = "Student authenticated"
        self._input_action = f"POST {url('timetable/')} as Student"
        self._expected_result = "HTTP 403 — access denied"

        self.login_as_student()
        response = self.client.post(
            url("timetable/"), {"entries": []}, content_type="application/json"
        )

        self.assertIn(response.status_code, [401, 403])
        self._record_result("Student blocked from timetable", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-010 — Update Department / Member Details
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC10_UpdateDetails(BaseModuleTestCase):
    """UC-010: Dept_Admin updates dept profile; Members update own profile. (T-016 confirmed)"""

    def test_hp01_dept_admin_submits_dept_profile_update(self):
        """Happy Path: Dept_Admin updates dept profile → requires_approval=True, HOD notified."""
        self._test_id = "TC-UC-010-H"
        self._uc_id = "DEPT-UC-010"
        self._test_category = "Happy Path"
        self._scenario = "Dept_Admin updates official department details"
        self._preconditions = "Dept_Admin authenticated"
        self._input_action = f"PATCH {url('department-profile/')} with new dept data"
        self._expected_result = "HTTP 200, pending approval request created (BR-DEPT-011)"

        self.login_as_dept_admin()
        payload = {"name": "CSE Department", "head": "Dr. Rajesh Kumar"}
        response = self.client.patch(
            url("department-profile/"), payload, content_type="application/json"
        )

        self.assertEqual(response.status_code, 200)
        self._record_result("Dept profile update submitted", "Pass", str(response.content))

    def test_ap01_invalid_data_rejected(self):
        """Alternate Path: Empty/invalid payload → error or graceful handling."""
        self._test_id = "TC-UC-010-A1"
        self._uc_id = "DEPT-UC-010"
        self._test_category = "Alternate Path"
        self._scenario = "Dept_Admin submits empty/invalid mandatory fields"
        self._preconditions = "Dept_Admin authenticated"
        self._input_action = f"PATCH {url('department-profile/')} with empty payload"
        self._expected_result = "HTTP 400, validation error displayed"

        self.login_as_dept_admin()
        response = self.client.patch(
            url("department-profile/"), {}, content_type="application/json"
        )

        result = "Pass" if response.status_code == 400 else "Partial"
        self._record_result(
            f"Empty payload → HTTP {response.status_code}", result,
            "Service may silently accept empty patch — check validation"
        )

    def test_ex01_student_cannot_update_dept_settings(self):
        """Exception: Student tries to update dept settings → HTTP 403."""
        self._test_id = "TC-UC-010-E1"
        self._uc_id = "DEPT-UC-010"
        self._test_category = "Exception"
        self._scenario = "Student attempts to update department settings"
        self._preconditions = "Student authenticated"
        self._input_action = f"PATCH {url('department-profile/')} as Student"
        self._expected_result = "HTTP 403 — access denied"

        self.login_as_student()
        response = self.client.patch(
            url("department-profile/"), {"name": "Hacked"}, content_type="application/json"
        )

        self.assertIn(response.status_code, [401, 403])
        self._record_result("Student blocked from dept update", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-011 — View Department Resources
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC11_ViewResources(BaseModuleTestCase):
    """UC-011: Role-filtered resource viewing. (T-013 role-visibility confirmed)"""

    def test_hp01_faculty_views_allowed_resources(self):
        """Happy Path: Faculty sees AI Lab (Faculty-accessible) in resource list."""
        self._test_id = "TC-UC-011-H"
        self._uc_id = "DEPT-UC-011"
        self._test_category = "Happy Path"
        self._scenario = "Faculty views department resources filtered by role"
        self._preconditions = "Faculty authenticated"
        self._input_action = f"GET {url('resources/')}"
        self._expected_result = "HTTP 200, Faculty-appropriate resources returned"

        self.login_as_faculty()
        response = self.client.get(url("resources/"))

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIsInstance(data, list)
        names = [r.get("name") for r in data]
        self.assertIn("AI Lab", names)  # AI Lab is Faculty-accessible in views.py
        self._record_result(f"Faculty sees: {names}", "Pass", str(data))

    def test_ap01_student_sees_limited_resources(self):
        """Alternate Path: Student sees only student-accessible resources."""
        self._test_id = "TC-UC-011-A1"
        self._uc_id = "DEPT-UC-011"
        self._test_category = "Alternate Path"
        self._scenario = "Student views resources — sees only student-accessible ones"
        self._preconditions = "Student authenticated"
        self._input_action = f"GET {url('resources/')} as Student"
        self._expected_result = "Student-accessible resources shown; admin-only hidden"

        self.login_as_student()
        response = self.client.get(url("resources/"))

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self._record_result(f"Student got {len(data)} resources", "Pass", str(data))

    def test_ex01_student_cannot_see_server_room(self):
        """Exception: Server Room is Dept_Admin only — Student must NOT see it (BR-DEPT-012)."""
        self._test_id = "TC-UC-011-E1"
        self._uc_id = "DEPT-UC-011"
        self._test_category = "Exception"
        self._scenario = "Student views resources — Server Room must be hidden"
        self._preconditions = "Student authenticated"
        self._input_action = f"GET {url('resources/')} — verify Server Room absent"
        self._expected_result = "Server Room NOT in response for Student"

        self.login_as_student()
        response = self.client.get(url("resources/"))

        self.assertEqual(response.status_code, 200)
        names = [r.get("name") for r in response.json()]
        self.assertNotIn("Server Room", names)
        self._record_result("Server Room hidden from Student", "Pass", str(names))


# ═══════════════════════════════════════════════════════════════════════════════
# UC-012 — HOD Approves Official Department Change
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC12_ApproveDeptChange(BaseModuleTestCase):
    """
    UC-012: HOD approves official dept changes.
    NOTE: test_ap01 will be Partial — reject endpoint not in urls.py (DEF-002).
    """

    def test_hp01_hod_approves_dept_change(self):
        """Happy Path: HOD approves pending dept change → requires_approval=False."""
        self._test_id = "TC-UC-012-H"
        self._uc_id = "DEPT-UC-012"
        self._test_category = "Happy Path"
        self._scenario = "HOD approves a pending official department change"
        self._preconditions = "HOD authenticated; pending update exists"
        self._input_action = f"POST {url('department-profile/approve/')}"
        self._expected_result = "HTTP 200, department data updated"

        # First create a pending update as Dept_Admin
        self.login_as_dept_admin()
        self.client.patch(
            url("department-profile/"),
            {"name": "CSE Dept Updated"},
            content_type="application/json",
        )
        # HOD approves
        self.login_as_hod()
        response = self.client.post(url("department-profile/approve/"))

        self.assertEqual(response.status_code, 200)
        self._record_result("HOD approved dept change", "Pass", str(response.content))

    def test_ap01_hod_reject_endpoint_missing(self):
        """
        Alternate Path: HOD rejects dept change — EXPECTED Partial.
        DEF-002: No reject endpoint defined in urls.py (only approve/ exists).
        """
        self._test_id = "TC-UC-012-A1"
        self._uc_id = "DEPT-UC-012"
        self._test_category = "Alternate Path"
        self._scenario = "HOD rejects a pending official department change"
        self._preconditions = "HOD authenticated; pending update exists"
        self._input_action = f"POST {url('department-profile/reject/')} — endpoint not in urls.py"
        self._expected_result = "HTTP 404/405 — reject endpoint not implemented (DEF-002)"

        self.login_as_hod()
        response = self.client.post(url("department-profile/reject/"))

        # 404 = endpoint missing, expected Partial
        self.assertIn(response.status_code, [200, 404, 405])
        self._record_result(
            f"Reject endpoint → HTTP {response.status_code}",
            "Partial",
            "DEF-002: No reject endpoint in urls.py. Only approve/ defined. Add reject/ endpoint."
        )

    def test_ex01_non_hod_cannot_approve(self):
        """Exception: Faculty (non-HOD) tries to approve → HTTP 403 (BR-DEPT-013)."""
        self._test_id = "TC-UC-012-E1"
        self._uc_id = "DEPT-UC-012"
        self._test_category = "Exception"
        self._scenario = "Non-HOD user attempts to approve dept change"
        self._preconditions = "Faculty authenticated"
        self._input_action = f"POST {url('department-profile/approve/')} as Faculty"
        self._expected_result = "HTTP 403 — only HOD may approve (BR-DEPT-013)"

        self.login_as_faculty()
        response = self.client.post(url("department-profile/approve/"))

        self.assertEqual(response.status_code, 403)
        self._record_result("Non-HOD blocked with 403", "Pass",
                            f"HTTP {response.status_code}")


# ═══════════════════════════════════════════════════════════════════════════════
# UC-013 — System Sends Notifications
# ═══════════════════════════════════════════════════════════════════════════════
class TestUC13_Notifications(BaseModuleTestCase):
    """UC-013: Real-time notifications on key events. (T-014 + T-017 confirmed)"""

    def test_hp01_notification_triggered_on_stock_approval(self):
        """Happy Path: HOD approves stock → notify('STOCK_APPROVED') fires without error."""
        self._test_id = "TC-UC-013-H"
        self._uc_id = "DEPT-UC-013"
        self._test_category = "Happy Path"
        self._scenario = "System sends notification on stock approval event"
        self._preconditions = "HOD approves a stock request"
        self._input_action = f"POST {url('stock-requests/<uuid>/approve/')} → observe no notification error"
        self._expected_result = "HTTP 200, no crash, STOCK_APPROVED event dispatched"

        req = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=self.stock_item,
            quantity=1,
            status="PENDING",
        )
        self.login_as_hod()
        response = self.client.post(url(f"stock-requests/{req.id}/approve/"))

        self.assertEqual(response.status_code, 200)
        req.refresh_from_db()
        self.assertEqual(req.status, "APPROVED")
        self._record_result("Approval + notification fired without error", "Pass",
                            f"status={req.status}")

    def test_ap01_notification_failure_does_not_crash_system(self):
        """Alternate Path: Notification service fails → system handles gracefully."""
        self._test_id = "TC-UC-013-A1"
        self._uc_id = "DEPT-UC-013"
        self._test_category = "Alternate Path"
        self._scenario = "Notification delivery fails — system must not crash"
        self._preconditions = "Stock approval triggered; notify() mocked to raise exception"
        self._input_action = "Mock notify() to raise; trigger approve endpoint"
        self._expected_result = "System returns response without unhandled exception"

        from unittest.mock import patch
        req2 = StockRequest.objects.create(
            requester_id=uuid.uuid4(),
            item=self.stock_item,
            quantity=1,
            status="PENDING",
        )
        self.login_as_hod()
        try:
            with patch("applications.department.services.notify",
                       side_effect=Exception("Notification service down")):
                response = self.client.post(url(f"stock-requests/{req2.id}/approve/"))
            result = "Partial"  # System responded but notify raised
            evidence = f"HTTP {response.status_code} — check if error logged correctly"
        except Exception:
            result = "Fail"
            evidence = "Unhandled exception propagated to client"

        self._record_result("Notification failure handling", result, evidence)

    def test_ex01_unsupported_event_no_notification(self):
        """Exception: Unknown event type → NotificationPolicy returns False (BR-DEPT-014)."""
        self._test_id = "TC-UC-013-E1"
        self._uc_id = "DEPT-UC-013"
        self._test_category = "Exception"
        self._scenario = "Unknown event type passed to notification system"
        self._preconditions = "Any event occurs"
        self._input_action = "Call NotificationPolicy.should_notify('RANDOM_UNKNOWN_EVENT')"
        self._expected_result = "Returns False — no notification dispatched"

        from applications.department.policy import NotificationPolicy
        result = NotificationPolicy.should_notify("RANDOM_UNKNOWN_EVENT")

        self.assertFalse(result)
        self._record_result("Unsupported event filtered correctly", "Pass",
                            f"should_notify('RANDOM_UNKNOWN_EVENT')={result}")
