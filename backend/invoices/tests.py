
from datetime import date
from decimal import Decimal

from django.test import TestCase

from accounts.models import User
from organizations.models import Organization
from vendors.models import Vendor
from invoices.models import Invoice, InvoiceItem
from invoices.serializers import InvoiceSerializer
from rest_framework.test import APIClient
from django.urls import reverse

from organizations.models import Membership

class InvoiceItemCalculationTests(TestCase):

    def setUp(self):

        self.user = User.objects.create_user(
            username="invoice_test_user",
            email="invoice_test@example.com",
            password="TestPassword123!",
        )

        self.organization = Organization.objects.create(
            name="Invoice Test Company",
            registration_number="INV-TEST-001",
            email="invoice-test@example.com",
            phone_number="+971500000001",
            address="Dubai, UAE",
        )

        self.vendor = Vendor.objects.create(
            organization=self.organization,
            name="Invoice Test Vendor",
            email="vendor-test@example.com",
        )

        self.invoice = Invoice.objects.create(
            organization=self.organization,
            vendor=self.vendor,
            invoice_number="TEST-INV-001",
            invoice_date=date(2026, 12, 27),
            due_date=date(2027, 1, 26),
            created_by=self.user,
        )

    def test_item_calculates_totals_correctly(self):

        item = InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Office chairs",
            quantity=Decimal("5"),
            unit_price=Decimal("300.00"),
            tax_rate=Decimal("5.00"),
        )

        self.assertEqual(
            item.line_subtotal,
            Decimal("1500.00"),
        )

        self.assertEqual(
            item.tax_amount,
            Decimal("75.00"),
        )

        self.assertEqual(
            item.line_total,
            Decimal("1575.00"),
        )

    def test_invoice_totals_update_when_item_is_added(self):

        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Office chairs",
            quantity=Decimal("5"),
            unit_price=Decimal("300.00"),
            tax_rate=Decimal("5.00"),
        )

        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Office desks",
            quantity=Decimal("2"),
            unit_price=Decimal("750.00"),
            tax_rate=Decimal("5.00"),
        )

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.subtotal,
            Decimal("3000.00"),
        )

        self.assertEqual(
            self.invoice.vat_total,
            Decimal("150.00"),
        )

        self.assertEqual(
            self.invoice.total_amount,
            Decimal("3150.00"),
        )

    def test_invoice_totals_update_when_item_is_deleted(self):

        item = InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Office chairs",
            quantity=Decimal("5"),
            unit_price=Decimal("300.00"),
            tax_rate=Decimal("5.00"),
        )

        item.delete()

        self.invoice.refresh_from_db()

        self.assertEqual(
            self.invoice.subtotal,
            Decimal("0.00"),
        )

        self.assertEqual(
            self.invoice.vat_total,
            Decimal("0.00"),
        )

        self.assertEqual(
            self.invoice.total_amount,
            Decimal("0.00"),
        )

    def test_invoice_item_count(self):

        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Office chairs",
            quantity=Decimal("5"),
            unit_price=Decimal("300.00"),
            tax_rate=Decimal("5.00"),
        )

        InvoiceItem.objects.create(
            invoice=self.invoice,
            description="Office desks",
            quantity=Decimal("2"),
            unit_price=Decimal("750.00"),
            tax_rate=Decimal("5.00"),
        )

        self.assertEqual(
            self.invoice.items.count(),
            2,
        )

class InvoiceAPITests(TestCase):

    def setUp(self):

        self.client = APIClient()

        self.user = User.objects.create_user(
            username="finance_staff",
            email="finance_staff@example.com",
            password="TestPassword123!",
        )

        self.organization = Organization.objects.create(
            name="API Test Company",
            registration_number="API-TEST-001",
            email="api-test@example.com",
            phone_number="+971500000002",
            address="Dubai, UAE",
        )

        self.vendor = Vendor.objects.create(
            organization=self.organization,
            name="API Test Vendor",
            email="api-vendor@example.com",
        )

        Membership.objects.create(
            user=self.user,
            organization=self.organization,
            role=Membership.Role.FINANCE_STAFF,
            is_active=True,
        )

        self.url = reverse(
            "organization-invoice-list-create",
            kwargs={
                "organization_id": self.organization.id,
            },
        )

        self.client.force_authenticate(user=self.user)

    def test_member_can_list_invoices(self):

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_member_cannot_access_another_organization(self):

        other_organization = Organization.objects.create(
            name="Another Company",
            registration_number="API-TEST-002",
            email="another@example.com",
            phone_number="+971500000003",
            address="Abu Dhabi, UAE",
        )

        other_url = reverse(
            "organization-invoice-list-create",
            kwargs={
                "organization_id": other_organization.id,
            },
        )

        response = self.client.get(other_url)

        self.assertEqual(response.status_code, 403)

    def test_member_cannot_retrieve_invoice_from_another_organization(self):

        other_organization = Organization.objects.create(
            name="Third Test Company",
            registration_number="API-TEST-004",
            email="third-company@example.com",
            phone_number="+971500000005",
            address="Dubai, UAE",
        )

        other_vendor = Vendor.objects.create(
            organization=other_organization,
            name="Third Test Vendor",
            email="third-vendor@example.com",
        )

        other_invoice = Invoice.objects.create(
            organization=other_organization,
            vendor=other_vendor,
            invoice_number="THIRD-INV-001",
            invoice_date=date(2026, 12, 27),
            due_date=date(2027, 1, 27),
        )

        detail_url = reverse(
            "organization-invoice-detail",
            kwargs={
                "organization_id": self.organization.id,
                "pk": other_invoice.id,
            },
        )
        response = self.client.get(detail_url)
        self.assertEqual(response.status_code, 404)

    def test_finance_staff_can_create_invoice_with_items(self):

        payload = {
            "vendor": str(self.vendor.id),
            "invoice_number": "API-INV-001",
            "invoice_date": "2026-12-27",
            "due_date": "2027-01-26",
            "currency": "AED",
            "description": "Office supplies",
            "items": [
                {
                    "description": "Office chairs",
                    "quantity": "5",
                    "unit_price": "300.00",
                    "tax_rate": "5.00",
                },
                {
                    "description": "Office desks",
                    "quantity": "2",
                    "unit_price": "750.00",
                    "tax_rate": "5.00",
                },
            ],
        }

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        invoice = Invoice.objects.get(
            invoice_number="API-INV-001",
        )

        self.assertEqual(invoice.items.count(), 2)
        self.assertEqual(invoice.subtotal, Decimal("3000.00"))
        self.assertEqual(invoice.vat_total, Decimal("150.00"))
        self.assertEqual(invoice.total_amount, Decimal("3150.00"))

    def test_invoice_cannot_be_created_without_items(self):

        payload = {
            "vendor": str(self.vendor.id),
            "invoice_number": "EMPTY-INV-001",
            "invoice_date": "2026-12-27",
            "due_date": "2027-01-27",
            "currency": "AED",
            "description": "Invoice without line items",
            "items": [],
        }

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.assertFalse(
            Invoice.objects.filter(
                invoice_number="EMPTY-INV-001",
            ).exists()
        )
        self.assertIn("items", response.data)
    def test_auditor_cannot_create_invoice(self):
        auditor = User.objects.create_user(
            username="api_auditor",
            email="api_auditor@example.com",
            password="TestPassword123!",
        )

        Membership.objects.create(
            user=auditor,
            organization=self.organization,
            role=Membership.Role.AUDITOR,
            is_active=True,
        )

        self.client.force_authenticate(user=auditor)

        payload = {
            "vendor": str(self.vendor.id),
            "invoice_number": "API-INV-002",
            "invoice_date": "2026-12-27",
            "due_date": "2027-01-26",
            "items": [
                {
                    "description": "Test item",
                    "quantity": "1",
                    "unit_price": "100.00",
                    "tax_rate": "5.00",
                },
            ],
        }

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 403)

    def test_invoice_cannot_use_vendor_from_another_organization(self):

        other_organization = Organization.objects.create(
            name="Other Vendor Company",
            registration_number="API-TEST-003",
            email="other-vendor@example.com",
            phone_number="+971500000004",
            address="Sharjah, UAE",
        )

        other_vendor = Vendor.objects.create(
            organization=other_organization,
            name="Other Organization Vendor",
            email="other-vendor@test.com",
        )

        payload = {
            "vendor": str(other_vendor.id),
            "invoice_number": "API-INV-003",
            "invoice_date": "2026-12-27",
            "due_date": "2027-01-26",
            "items": [
                {
                    "description": "Test item",
                    "quantity": "1",
                    "unit_price": "100.00",
                    "tax_rate": "5.00",
                },
            ],
        }

        response = self.client.post(
            self.url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            Invoice.objects.filter(
                invoice_number="API-INV-003",
            ).exists()
        )

    def test_draft_invoice_can_be_updated(self):

        invoice = Invoice.objects.create(
            organization=self.organization,
            vendor=self.vendor,
            invoice_number="DRAFT-INV-001",
            invoice_date=date(2026, 12, 27),
            due_date=date(2027, 1, 26),
            created_by=self.user,
        )

        detail_url = reverse(
            "organization-invoice-detail",
            kwargs={
                "organization_id": self.organization.id,
                "pk": invoice.id,
            },
        )

        response = self.client.patch(
            detail_url,
            {"description": "Updated draft invoice"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        invoice.refresh_from_db()

        self.assertEqual(
            invoice.description,
            "Updated draft invoice",
        )

    def test_submitted_invoice_cannot_be_updated(self):

        invoice = Invoice.objects.create(
            organization=self.organization,
            vendor=self.vendor,
            invoice_number="SUBMITTED-INV-001",
            invoice_date=date(2026, 12, 27),
            due_date=date(2027, 1, 26),
            approval_status=Invoice.ApprovalStatus.SUBMITTED,
            created_by=self.user,
        )

        detail_url = reverse(
            "organization-invoice-detail",
            kwargs={
                "organization_id": self.organization.id,
                "pk": invoice.id,
            },
        )

        response = self.client.patch(
            detail_url,
            {"description": "Unauthorized modification"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        invoice.refresh_from_db()

        self.assertNotEqual(
            invoice.description,
            "Unauthorized modification",
        )

    def test_serializer_rejects_modification_of_submitted_invoice(self):

        invoice = Invoice.objects.create(
            organization=self.organization,
            vendor=self.vendor,
            invoice_number="SERIALIZER-LOCK-001",
            invoice_date=date(2026, 12, 27),
            due_date=date(2027, 1, 26),
            approval_status=Invoice.ApprovalStatus.SUBMITTED,
            created_by=self.user,
        )

        serializer = InvoiceSerializer(
            instance=invoice,
            data={
                "description": "Unauthorized serializer modification"
            },
            partial=True,
        )

        self.assertFalse(serializer.is_valid())

        self.assertIn("non_field_errors", serializer.errors)

        invoice.refresh_from_db()

        self.assertNotEqual(
            invoice.description,
            "Unauthorized serializer modification",
        )

    def test_invoice_items_cannot_be_updated_through_general_endpoint(self):

        invoice = Invoice.objects.create(
            organization=self.organization,
            vendor=self.vendor,
            invoice_number="ITEM-LOCK-001",
            invoice_date=date(2026, 12, 27),
            due_date=date(2027, 1, 26),
            created_by=self.user,
        )

        item = InvoiceItem.objects.create(
            invoice=invoice,
            description="Original office chair",
            quantity=Decimal("2"),
            unit_price=Decimal("300.00"),
            tax_rate=Decimal("5.00"),
        )

        detail_url = reverse(
            "organization-invoice-detail",
            kwargs={
                "organization_id": self.organization.id,
                "pk": invoice.id,
            },
        )

        payload = {
            "items": [
                {
                    "description": "Modified office chair",
                    "quantity": "5",
                    "unit_price": "500.00",
                    "tax_rate": "5.00",
                }
            ]
        }

        response = self.client.patch(
            detail_url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        item.refresh_from_db()

        self.assertEqual(
            item.description,
            "Original office chair",
        )