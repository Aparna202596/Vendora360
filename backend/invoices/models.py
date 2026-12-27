import uuid

from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from django.db.models import Sum
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Invoice(models.Model):

    class ApprovalStatus(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        SUBMITTED = "SUBMITTED", "Submitted"
        UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"
        CANCELLED = "CANCELLED", "Cancelled"

    class PaymentStatus(models.TextChoices):
        UNPAID = "UNPAID", "Unpaid"
        PARTIALLY_PAID = "PARTIALLY_PAID", "Partially Paid"
        PAID = "PAID", "Paid"

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.PROTECT,
        related_name="invoices",
    )

    vendor = models.ForeignKey(
        "vendors.Vendor",
        on_delete=models.PROTECT,
        related_name="invoices",
    )

    invoice_number = models.CharField(
        max_length=100,
    )

    invoice_date = models.DateField()

    due_date = models.DateField()

    currency = models.CharField(
        max_length=3,
        default="AED",
    )

    description = models.TextField(
        blank=True,
    )

    subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    vat_total = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    total_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    approval_status = models.CharField(
        max_length=20,
        choices=ApprovalStatus.choices,
        default=ApprovalStatus.DRAFT,
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.UNPAID,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_invoices",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=[
                    "organization",
                    "vendor",
                    "invoice_number",
                ],
                name="unique_invoice_number_per_vendor",
            ),
        ]

        indexes = [
            models.Index(
                fields=["organization", "approval_status"],
                name="invoice_org_approval_idx",
            ),
            models.Index(
                fields=["organization", "payment_status"],
                name="invoice_org_payment_idx",
            ),
        ]

        ordering = ["-invoice_date", "-created_at"]

    def clean(self):
        super().clean()

        if (
            self.vendor_id
            and self.organization_id
            and self.vendor.organization_id != self.organization_id
        ):
            raise ValidationError({
                "vendor": "The selected vendor does not belong to this organization."
            })

        if self.due_date and self.invoice_date:
            if self.due_date < self.invoice_date:
                raise ValidationError({
                    "due_date": "Due date cannot be earlier than invoice date."
                })

    def __str__(self):
        return f"{self.invoice_number} - {self.vendor.name}"


class InvoiceItem(models.Model):

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="items",
    )

    description = models.CharField(
        max_length=500,
    )

    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        validators=[MinValueValidator(Decimal("0.001"))],
    )

    unit_price = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    tax_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=Decimal("5.00"),
        validators=[
            MinValueValidator(Decimal("0.00")),
            MaxValueValidator(Decimal("100.00")),
        ],
    )

    line_subtotal = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    tax_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    line_total = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=0,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["created_at"]

    def calculate_totals(self):

        rounding = Decimal("0.01")

        self.line_subtotal = (
            self.quantity * self.unit_price
        ).quantize(rounding, rounding=ROUND_HALF_UP)

        self.tax_amount = (
            self.line_subtotal * self.tax_rate / Decimal("100")
        ).quantize(rounding, rounding=ROUND_HALF_UP)

        self.line_total = (
            self.line_subtotal + self.tax_amount
        ).quantize(rounding, rounding=ROUND_HALF_UP)

    @transaction.atomic
    def save(self, *args, **kwargs):

        self.calculate_totals()

        super().save(*args, **kwargs)

        self.invoice.refresh_from_db()

        totals = self.invoice.items.aggregate(
            subtotal=Sum("line_subtotal"),
            vat_total=Sum("tax_amount"),
            total_amount=Sum("line_total"),
        )

        Invoice.objects.filter(pk=self.invoice_id).update(
            subtotal=totals["subtotal"] or Decimal("0.00"),
            vat_total=totals["vat_total"] or Decimal("0.00"),
            total_amount=totals["total_amount"] or Decimal("0.00"),
        )

    @transaction.atomic
    def delete(self, *args, **kwargs):

        invoice_id = self.invoice_id

        result = super().delete(*args, **kwargs)

        totals = InvoiceItem.objects.filter(
            invoice_id=invoice_id
        ).aggregate(
            subtotal=Sum("line_subtotal"),
            vat_total=Sum("tax_amount"),
            total_amount=Sum("line_total"),
        )

        Invoice.objects.filter(pk=invoice_id).update(
            subtotal=totals["subtotal"] or Decimal("0.00"),
            vat_total=totals["vat_total"] or Decimal("0.00"),
            total_amount=totals["total_amount"] or Decimal("0.00"),
        )

        return result

    def __str__(self):
        return self.description
