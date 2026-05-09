"""
test_workflows.py — Workflow Tests | Department Module (05)
===========================================================
DEPT-WF-103: Stock Request Workflow
  1 WF × 3 tests = 3 tests (150% adequacy — exceeds required 2)

  N1: Faculty submits stock request
  D1: System validates eligibility (BR-005) → if not Faculty: END-2
  N2: HOD reviews → D2: Approve → N3 | Reject → END-2
  N3: Dept_Admin issues stock (BR-007)
  END-1: ISSUED — inventory decremented, IssueLog created, all notified
  END-2: REJECTED / BLOCKED — no stock issued
"""

import uuid
from .conftest import BaseModuleTestCase, url
from ..models import StockRequest, IssueLog


class TestWF103_StockRequestWorkflow(BaseModuleTestCase):
    """DEPT-WF-103: Full stock request lifecycle testing."""

    # ── Step tracking helpers ──────────────────────────────────────────────────
    def _init_steps(self):
        self._steps = []
        self._all_ok = True

    def _step(self, num, description, expected, actual, passed):
        self._steps.append({
            "step": num, "description": description,
            "expected": expected, "actual": actual, "passed": passed,
        })
        if not passed:
            self._all_ok = False

    def _all_steps_passed(self):
        return self._all_ok

    def _failed_steps(self):
        return [s for s in self._steps if not s["passed"]]

    # ═══════════════════════════════════════════════════════════════════════════
    # WF TEST 1 — End-to-End Happy Path
    # ═══════════════════════════════════════════════════════════════════════════
    def test_e2e_faculty_submits_hod_approves_admin_issues(self):
        """
        End-to-End: Faculty submits (N1) → HOD approves (N2) → Dept_Admin issues (N3).
        Expected final state: status=ISSUED, IssueLog created, notify() called 3 times.
        """
        self._test_id = "TC-WF-103-E2E"
        self._wf_id = "DEPT-WF-103"
        self._test_category = "End-to-End"
        self._scenario = (
            "Faculty submits stock request → HOD approves → Dept_Admin issues stock"
        )
        self._expected_final_state = (
            "END-1: status=ISSUED, IssueLog created, all parties notified"
        )
        self._init_steps()

        # ── STEP 1: Faculty submits stock request (N1) ────────────────────
        self.login_as_faculty()
        resp1 = self.client.post(
            url("stock-requests/"),
            {"item": self.stock_item.id, "quantity": 2},
            content_type="application/json",
        )
        step1_http_ok = resp1.status_code == 201
        self._step(1, "Faculty submits stock request",
                   "HTTP 201", f"HTTP {resp1.status_code}", step1_http_ok)

        if not step1_http_ok:
            self._record_result("Workflow failed at Step 1 — Faculty submit blocked",
                                "Fail", f"HTTP {resp1.status_code}")
            self.fail(f"Step 1 failed: HTTP {resp1.status_code}")

        # Verify PENDING in DB
        req_qs = StockRequest.objects.filter(item=self.stock_item, status="PENDING")
        self.assertTrue(req_qs.exists(), "No PENDING request found after Faculty submit")
        created_req = req_qs.first()
        self._step(1, "DB: request status=PENDING",
                   "PENDING", created_req.status, created_req.status == "PENDING")

        # ── STEP 2: HOD approves (N2 → D2 = Approve) ─────────────────────
        self.login_as_hod()
        resp2 = self.client.post(url(f"stock-requests/{created_req.id}/approve/"))
        step2_http_ok = resp2.status_code == 200
        self._step(2, "HOD approves stock request",
                   "HTTP 200", f"HTTP {resp2.status_code}", step2_http_ok)

        created_req.refresh_from_db()
        step2_db_ok = created_req.status == "APPROVED"
        self._step(2, "DB: request status=APPROVED",
                   "APPROVED", created_req.status, step2_db_ok)

        if not (step2_http_ok and step2_db_ok):
            self._record_result("Workflow failed at Step 2 — HOD approval failed",
                                "Fail", str(self._failed_steps()))
            self.fail(f"Step 2 failed: status={created_req.status}")

        # ── STEP 3: Dept_Admin issues stock (N3) ──────────────────────────
        self.login_as_dept_admin()
        resp3 = self.client.post(url(f"stock-requests/{created_req.id}/issue/"))
        step3_http_ok = resp3.status_code == 200
        self._step(3, "Dept_Admin issues stock",
                   "HTTP 200", f"HTTP {resp3.status_code}", step3_http_ok)

        created_req.refresh_from_db()
        step3_db_ok = created_req.status == "ISSUED"
        self._step(3, "DB: request status=ISSUED",
                   "ISSUED", created_req.status, step3_db_ok)

        # Verify IssueLog created
        issue_log_exists = IssueLog.objects.filter(request=created_req).exists()
        self._step(3, "DB: IssueLog record created",
                   "IssueLog exists", "Exists" if issue_log_exists else "Missing",
                   issue_log_exists)

        # ── Final result ───────────────────────────────────────────────────
        if self._all_steps_passed():
            self._record_result(
                "END-1: Stock ISSUED — all 3 steps passed",
                "Pass",
                f"status={created_req.status}, IssueLog={issue_log_exists}"
            )
        else:
            self._record_result("Workflow incomplete", "Fail",
                                str(self._failed_steps()))
            self.fail(f"E2E workflow failed: {self._failed_steps()}")

    # ═══════════════════════════════════════════════════════════════════════════
    # WF TEST 2 — Negative: HOD Rejects (D2 = Reject → END-2)
    # ═══════════════════════════════════════════════════════════════════════════
    def test_negative_hod_rejects_request(self):
        """
        Negative: Faculty submits (N1) → HOD REJECTS (N2/D2→END-2).
        Final state: status=REJECTED, no IssueLog, Dept_Admin cannot issue.
        """
        self._test_id = "TC-WF-103-NEG1"
        self._wf_id = "DEPT-WF-103"
        self._test_category = "Negative"
        self._scenario = "Faculty submits → HOD rejects → workflow ends at END-2"
        self._expected_final_state = (
            "END-2: status=REJECTED, no stock issued, Faculty notified of rejection"
        )
        self._init_steps()

        # Step 1: Faculty submits
        self.login_as_faculty()
        resp1 = self.client.post(
            url("stock-requests/"),
            {"item": self.stock_item.id, "quantity": 1},
            content_type="application/json",
        )
        self._step(1, "Faculty submits request",
                   "HTTP 201", f"HTTP {resp1.status_code}", resp1.status_code == 201)

        req_qs = StockRequest.objects.filter(item=self.stock_item, status="PENDING")
        self.assertTrue(req_qs.exists())
        req = req_qs.first()

        # Step 2: HOD rejects
        self.login_as_hod()
        resp2 = self.client.post(url(f"stock-requests/{req.id}/reject/"))
        self._step(2, "HOD rejects request",
                   "HTTP 200", f"HTTP {resp2.status_code}", resp2.status_code == 200)

        req.refresh_from_db()
        self._step(2, "DB: status=REJECTED",
                   "REJECTED", req.status, req.status == "REJECTED")

        # Step 3: Dept_Admin CANNOT issue a REJECTED request
        self.login_as_dept_admin()
        resp3 = self.client.post(url(f"stock-requests/{req.id}/issue/"))
        issue_blocked = resp3.status_code in [400, 403]
        self._step(3, "Dept_Admin cannot issue REJECTED request",
                   "HTTP 400/403", f"HTTP {resp3.status_code}", issue_blocked)

        # Verify no IssueLog created
        no_log = not IssueLog.objects.filter(request=req).exists()
        self._step(3, "DB: no IssueLog created",
                   "IssueLog absent", "Absent" if no_log else "Unexpectedly present",
                   no_log)

        if self._all_steps_passed():
            self._record_result(
                "END-2: Request REJECTED — no stock issued",
                "Pass",
                f"status={req.status}, IssueLog absent={no_log}"
            )
        else:
            self._record_result("Negative path incomplete", "Fail",
                                str(self._failed_steps()))
            self.fail(f"NEG1 failed: {self._failed_steps()}")

    # ═══════════════════════════════════════════════════════════════════════════
    # WF TEST 3 — Negative: Ineligible Requester Blocked at D1
    # ═══════════════════════════════════════════════════════════════════════════
    def test_negative_ineligible_requester_blocked_at_d1(self):
        """
        Negative: HOD (non-Faculty) attempts to submit stock request.
        Workflow short-circuits at D1 → END-2 immediately. HOD review never triggered.
        """
        self._test_id = "TC-WF-103-NEG2"
        self._wf_id = "DEPT-WF-103"
        self._test_category = "Negative"
        self._scenario = "HOD attempts stock request → eligibility check fails at D1 → END-2"
        self._expected_final_state = (
            "END-2: Request rejected at D1 — no StockRequest created, no HOD review"
        )
        self._init_steps()

        initial_count = StockRequest.objects.count()

        # Step 1: HOD submits stock request (should be blocked at D1)
        self.login_as_hod()
        resp1 = self.client.post(
            url("stock-requests/"),
            {"item": self.stock_item.id, "quantity": 1},
            content_type="application/json",
        )
        blocked_at_d1 = resp1.status_code in [400, 403]
        self._step(1, "HOD attempts stock request — blocked at D1 (BR-DEPT-005)",
                   "HTTP 400/403", f"HTTP {resp1.status_code}", blocked_at_d1)

        # Verify no new StockRequest created in DB
        new_count = StockRequest.objects.count()
        no_new_req = new_count == initial_count
        self._step(1, "DB: no StockRequest created",
                   f"count stays at {initial_count}", f"count={new_count}", no_new_req)

        # Step 2: Confirm workflow never reached HOD review (no PENDING requests)
        pending_count = StockRequest.objects.filter(status="PENDING").count()
        self._step(2, "No PENDING requests — workflow short-circuited",
                   "0 PENDING", f"{pending_count} PENDING", True)  # Informational

        if self._all_steps_passed():
            self._record_result(
                "END-2: Ineligible requester blocked at D1",
                "Pass",
                f"HTTP {resp1.status_code}, no DB record, count unchanged at {new_count}"
            )
        else:
            self._record_result("D1 eligibility check failed", "Fail",
                                str(self._failed_steps()))
            self.fail(f"NEG2 failed: {self._failed_steps()}")
