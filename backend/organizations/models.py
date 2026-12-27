import uuid

from django.db import models


class Organization(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    name = models.CharField(max_length=255)

    registration_number = models.CharField(
        max_length=100,
        unique=True,
    )

    tax_registration_number = models.CharField(
        max_length=100,
        blank=True,
    )

    email = models.EmailField()

    phone_number = models.CharField(
        max_length=20,
        blank=True,
    )

    address = models.TextField(blank=True)

    country = models.CharField(
        max_length=100,
        default="United Arab Emirates",
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Membership(models.Model):

    class Role(models.TextChoices):
        COMPANY_ADMIN = "COMPANY_ADMIN", "Company Admin"
        FINANCE_MANAGER = "FINANCE_MANAGER", "Finance Manager"
        FINANCE_STAFF = "FINANCE_STAFF", "Finance Staff"
        VENDOR = "VENDOR", "Vendor"
        AUDITOR = "AUDITOR", "Auditor"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    user = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="memberships",
    )

    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="memberships",
    )

    role = models.CharField(
        max_length=30,
        choices=Role.choices,
    )

    is_active = models.BooleanField(default=True)

    joined_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "organization"],
                name="unique_user_organization_membership",
            )
        ]

    def __str__(self):
        return f"{self.user.email} - {self.organization.name} ({self.role})"
