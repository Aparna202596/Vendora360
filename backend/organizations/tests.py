from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIRequestFactory

from .models import Membership, Organization
from .permissions import IsActiveOrganizationMember

User = get_user_model()


class OrganizationPermissionTests(TestCase):

    def setUp(self):

        self.factory = APIRequestFactory()
        self.permission = IsActiveOrganizationMember()

        self.user_a = User.objects.create_user(
            email="usera@example.com",
            username="usera",
            password="TestPassword123!",
        )

        self.user_b = User.objects.create_user(
            email="userb@example.com",
            username="userb",
            password="TestPassword123!",
        )

        self.organization_a = Organization.objects.create(
            name="Company A",
            registration_number="TEST-A-001",
            email="companya@example.com",
        )

        self.organization_b = Organization.objects.create(
            name="Company B",
            registration_number="TEST-B-001",
            email="companyb@example.com",
        )

        Membership.objects.create(
            user=self.user_a,
            organization=self.organization_a,
            role=Membership.Role.FINANCE_STAFF,
        )

    def check_permission(self, user, organization_id):

        request = self.factory.get("/")
        request.user = user

        view = type(
            "MockView",
            (),
            {"kwargs": {"organization_id": str(organization_id)}},
        )()

        return self.permission.has_permission(request, view)

    def test_active_member_can_access_organization(self):

        result = self.check_permission(
            self.user_a,
            self.organization_a.id,
        )

        self.assertTrue(result)

    def test_user_cannot_access_another_organization(self):

        result = self.check_permission(
            self.user_a,
            self.organization_b.id,
        )

        self.assertFalse(result)

    def test_user_without_membership_is_denied(self):

        result = self.check_permission(
            self.user_b,
            self.organization_a.id,
        )

        self.assertFalse(result)

    def test_inactive_membership_is_denied(self):

        Membership.objects.filter(
            user=self.user_a,
            organization=self.organization_a,
        ).update(is_active=False)

        result = self.check_permission(
            self.user_a,
            self.organization_a.id,
        )

        self.assertFalse(result)

    def test_inactive_organization_is_denied(self):

        Organization.objects.filter(
            id=self.organization_a.id,
        ).update(is_active=False)

        result = self.check_permission(
            self.user_a,
            self.organization_a.id,
        )

        self.assertFalse(result)