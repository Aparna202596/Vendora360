
import uuid

from django.conf import settings
from django.db import models
from django.db.models import Q


class Vendor(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        ACTIVE = "ACTIVE", "Active"
        SUSPENDED = "SUSPENDED", "Suspended"
        REJECTED = "REJECTED", "Rejected"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.PROTECT,
        related_name="vendors",
    )

    name = models.CharField(max_length=255)

    registration_number = models.CharField(
        max_length=100,
        blank=True,
    )

    tax_registration_number = models.CharField(
        max_length=100,
        blank=True,
    )

    contact_person = models.CharField(
        max_length=255,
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

    payment_terms_days = models.PositiveSmallIntegerField(
        default=30,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_vendors",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "email"],
                name="unique_vendor_email_per_organization",
            ),
            models.UniqueConstraint(
                fields=["organization", "registration_number"],
                condition=~Q(registration_number=""),
                name="unique_vendor_registration_per_organization",
            ),
        ]

        indexes = [
            models.Index(
                fields=["organization", "status"],
                name="vendor_org_status_idx",
            ),
        ]

        ordering = ["name"]

    def __str__(self):
        return f"{self.name} - {self.organization.name}"

