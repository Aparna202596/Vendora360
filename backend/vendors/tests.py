from django.urls import reverse
from rest_framework.test import APIClient

from organizations.models import Membership

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase

from organizations.models import Organization
from .models import Vendor

User = get_user_model()


class VendorModelTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            email="vendoradmin@example.com",
            username="vendoradmin",
            password="TestPassword123!",
        )

        self.organization = Organization.objects.create(
            name="Test Organization",
            registration_number="ORG-TEST-001",
            email="org@example.com",
        )

    def create_vendor(self, email, registration_number=""):
        return Vendor.objects.create(
            organization=self.organization,
            name="Test Vendor",
            email=email,
            registration_number=registration_number,
            created_by=self.user,
        )

    def test_vendor_is_created_successfully(self):
        vendor = self.create_vendor("vendor@example.com")

        self.assertEqual(vendor.organization, self.organization)
        self.assertEqual(vendor.status, Vendor.Status.PENDING)
        self.assertEqual(vendor.created_by, self.user)

    def test_duplicate_email_in_same_organization_is_rejected(self):
        self.create_vendor("duplicate@example.com")

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_vendor("duplicate@example.com")

    def test_duplicate_registration_number_is_rejected(self):
        self.create_vendor(
            "vendor1@example.com",
            "REG-001",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                self.create_vendor(
                    "vendor2@example.com",
                    "REG-001",
                )

    def test_blank_registration_numbers_are_allowed(self):
        vendor1 = self.create_vendor("vendor1@example.com")
        vendor2 = self.create_vendor("vendor2@example.com")

        self.assertEqual(vendor1.registration_number, "")
        self.assertEqual(vendor2.registration_number, "")

    def test_vendor_status_defaults_to_pending(self):
        vendor = self.create_vendor("pending@example.com")

        self.assertEqual(vendor.status, Vendor.Status.PENDING)


class VendorAPITests(TestCase):

    def setUp(self):

        self.client = APIClient()

        self.user_a = User.objects.create_user(
            email="finance@example.com",
            username="finance",
            password="TestPassword123!",
        )

        self.user_b = User.objects.create_user(
            email="other@example.com",
            username="other",
            password="TestPassword123!",
        )

        self.organization_a = Organization.objects.create(
            name="Company A",
            registration_number="API-ORG-A",
            email="companya@example.com",
        )

        self.organization_b = Organization.objects.create(
            name="Company B",
            registration_number="API-ORG-B",
            email="companyb@example.com",
        )

        Membership.objects.create(
            user=self.user_a,
            organization=self.organization_a,
            role=Membership.Role.FINANCE_STAFF,
        )

        Membership.objects.create(
            user=self.user_b,
            organization=self.organization_b,
            role=Membership.Role.FINANCE_STAFF,
        )

        self.vendor_b = Vendor.objects.create(
            organization=self.organization_b,
            name="Company B Vendor",
            email="vendorb@example.com",
        )

        self.list_url = reverse(
            "organization-vendor-list-create",
            kwargs={
                "organization_id": self.organization_a.id,
            },
        )

        self.client.force_authenticate(user=self.user_a)

    def test_member_can_list_organization_vendors(self):

        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, 200)

    def test_member_cannot_access_another_organization(self):

        other_url = reverse(
            "organization-vendor-list-create",
            kwargs={
                "organization_id": self.organization_b.id,
            },
        )

        response = self.client.get(other_url)

        self.assertEqual(response.status_code, 403)

    def test_vendor_from_another_organization_is_hidden(self):

        detail_url = reverse(
            "organization-vendor-detail",
            kwargs={
                "organization_id": self.organization_a.id,
                "pk": self.vendor_b.id,
            },
        )

        response = self.client.get(detail_url)

        self.assertEqual(response.status_code, 404)

    def test_finance_staff_can_create_vendor(self):

        payload = {
            "name": "New Test Vendor",
            "email": "newvendor@example.com",
            "registration_number": "NEW-REG-001",
            "contact_person": "Test Contact",
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        vendor = Vendor.objects.get(
            email="newvendor@example.com",
        )

        self.assertEqual(
            vendor.organization,
            self.organization_a,
        )

        self.assertEqual(vendor.created_by, self.user_a)

    def test_auditor_cannot_create_vendor(self):

        Membership.objects.filter(
            user=self.user_a,
            organization=self.organization_a,
        ).update(role=Membership.Role.AUDITOR)

        payload = {
            "name": "Unauthorized Vendor",
            "email": "unauthorized@example.com",
        }

        response = self.client.post(
            self.list_url,
            payload,
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        self.assertFalse(
            Vendor.objects.filter(
                email="unauthorized@example.com",
            ).exists()
        )
