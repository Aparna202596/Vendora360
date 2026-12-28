
from datetime import date

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase

from accounts.models import User
from organizations.models import Organization, Membership
from vendors.models import Vendor
from invoices.models import Invoice
from approvals.models import Approval
from approvals.services import process_approval


class ApprovalWorkflowServiceTests(TestCase):

    def setUp(self):
        self.organization = Organization.objects.create(
            name="Approval Test Company",
            registration_number="APP-TEST-001",
            email="approval-test@example.com",
            phone_number="+971500000001",
            address="Dubai, UAE",
        )

        self.vendor = Vendor.objects.create(
            organization=self.organization,
            name="Approval Test Vendor",
            email="approval-vendor@example.com",
        )

        self.staff = User.objects.create_user(
            username="approval_staff",
            email="approval_staff@example.com",
            password="TestPassword123!",
        )

        self.manager = User.objects.create_user(
            username="approval_manager",
            email="approval_manager@example.com",
            password="TestPassword123!",
        )

        self.auditor = User.objects.create_user(
            username="approval_auditor",
            email="approval_auditor@example.com",
            password="TestPassword123!",
        )

        Membership.objects.create(
            user=self.staff,
            organization=self.organization,
            role=Membership.Role.FINANCE_STAFF,
        )

        Membership.objects.create(
            user=self.manager,
            organization=self.organization,
            role=Membership.Role.FINANCE_MANAGER,
        )

        Membership.objects.create(
            user=self.auditor,
            organization=self.organization,
            role=Membership.Role.AUDITOR,
        )

        self.invoice = Invoice.objects.create(
            organization=self.organization,
            vendor=self.vendor,
            invoice_number="APP-INV-001",
            invoice_date=date(2026, 12, 27),
            due_date=date(2027, 1, 27),
            created_by=self.staff,
        )

    def perform_action(self, action, user, comments=""):
        return process_approval(
            organization_id=self.organization.id,
            invoice_id=self.invoice.id,
            performed_by=user,
            action=action,
            comments=comments,
        )

    def test_finance_staff_can_submit_draft_invoice(self):
        approval = self.perform_action(
            Approval.Action.SUBMITTED,
            self.staff,
            "Invoice submitted for review.",
        )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.approval_status,
            Invoice.ApprovalStatus.SUBMITTED,
        )

        self.assertEqual(
            approval.action,
            Approval.Action.SUBMITTED,
        )

        self.assertEqual(
            approval.performed_by,
            self.staff,
        )

        self.assertEqual(
            Approval.objects.filter(invoice=self.invoice).count(),
            1,
        )

    def test_manager_can_complete_approval_workflow(self):
        self.perform_action(
            Approval.Action.SUBMITTED,
            self.staff,
        )

        self.perform_action(
            Approval.Action.UNDER_REVIEW,
            self.manager,
        )

        self.perform_action(
            Approval.Action.APPROVED,
            self.manager,
            "Invoice approved.",
        )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.approval_status,
            Invoice.ApprovalStatus.APPROVED,
        )

        self.assertEqual(
            self.invoice.payment_status,
            Invoice.PaymentStatus.UNPAID,
        )

        self.assertEqual(
            Approval.objects.filter(invoice=self.invoice).count(),
            3,
        )

    def test_manager_can_reject_invoice(self):
        self.perform_action(
            Approval.Action.SUBMITTED,
            self.staff,
        )

        self.perform_action(
            Approval.Action.UNDER_REVIEW,
            self.manager,
        )

        self.perform_action(
            Approval.Action.REJECTED,
            self.manager,
            "Invoice requires correction.",
        )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.approval_status,
            Invoice.ApprovalStatus.REJECTED,
        )

        self.assertEqual(
            Approval.objects.filter(
                invoice=self.invoice,
                action=Approval.Action.REJECTED,
            ).count(),
            1,
        )

    def test_finance_staff_cannot_start_review(self):
        self.perform_action(
            Approval.Action.SUBMITTED,
            self.staff,
        )

        with self.assertRaises(PermissionDenied):
            self.perform_action(
                Approval.Action.UNDER_REVIEW,
                self.staff,
            )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.approval_status,
            Invoice.ApprovalStatus.SUBMITTED,
        )

        self.assertEqual(
            Approval.objects.filter(invoice=self.invoice).count(),
            1,
        )

    def test_auditor_cannot_submit_invoice(self):
        with self.assertRaises(PermissionDenied):
            self.perform_action(
                Approval.Action.SUBMITTED,
                self.auditor,
            )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.approval_status,
            Invoice.ApprovalStatus.DRAFT,
        )

        self.assertFalse(
            Approval.objects.filter(invoice=self.invoice).exists()
        )

    def test_cannot_approve_invoice_before_review(self):
        with self.assertRaises(ValidationError):
            self.perform_action(
                Approval.Action.APPROVED,
                self.manager,
            )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.approval_status,
            Invoice.ApprovalStatus.DRAFT,
        )

        self.assertFalse(
            Approval.objects.filter(invoice=self.invoice).exists()
        )

    def test_cannot_access_invoice_from_another_organization(self):
        other_organization = Organization.objects.create(
            name="Other Approval Company",
            registration_number="APP-TEST-002",
            email="other-approval@example.com",
        )

        other_vendor = Vendor.objects.create(
            organization=other_organization,
            name="Other Approval Vendor",
            email="other-vendor@example.com",
        )

        other_invoice = Invoice.objects.create(
            organization=other_organization,
            vendor=other_vendor,
            invoice_number="OTHER-APP-INV-001",
            invoice_date=date(2026, 12, 27),
            due_date=date(2027, 1, 27),
        )

        with self.assertRaises(ValidationError):
            process_approval(
                organization_id=self.organization.id,
                invoice_id=other_invoice.id,
                performed_by=self.staff,
                action=Approval.Action.SUBMITTED,
            )

        self.assertFalse(
            Approval.objects.filter(invoice=other_invoice).exists()
        )

    def test_inactive_membership_cannot_submit_invoice(self):
        Membership.objects.filter(
            user=self.staff,
            organization=self.organization,
        ).update(is_active=False)

        with self.assertRaises(PermissionDenied):
            self.perform_action(
                Approval.Action.SUBMITTED,
                self.staff,
            )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.approval_status,
            Invoice.ApprovalStatus.DRAFT,
        )

    def test_invalid_action_is_rejected(self):
        with self.assertRaises(ValidationError):
            self.perform_action(
                "INVALID_ACTION",
                self.staff,
            )

        self.assertFalse(
            Approval.objects.filter(invoice=self.invoice).exists()
        )
