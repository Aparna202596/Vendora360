from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Approval(models.Model):

    class Action(models.TextChoices):
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"

    id = models.BigAutoField(
        primary_key=True,
    )

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.PROTECT,
        related_name="approval_events",
    )

    invoice = models.ForeignKey(
        "invoices.Invoice",
        on_delete=models.PROTECT,
        related_name="approval_events",
    )

    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approval_events",
    )

    action = models.CharField(
        max_length=20,
        choices=Action.choices,
    )

    comments = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:

        ordering = ["created_at"]

        indexes = [
            models.Index(
                fields=["organization", "created_at"],
                name="approval_org_created_idx",
            ),
            models.Index(
                fields=["invoice", "created_at"],
                name="approval_invoice_created_idx",
            ),
        ]

    def clean(self):
        super().clean()

        if (
            self.invoice_id
            and self.organization_id
            and self.invoice.organization_id != self.organization_id
        ):
            raise ValidationError({
                "organization": (
                    "The approval organization must match the invoice organization."
                )
            })

    def __str__(self):
        return (
            f"{self.invoice.invoice_number} - "
            f"{self.get_action_display()}"
        )