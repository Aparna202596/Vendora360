
from django.contrib import admin

from .models import Invoice, InvoiceItem


class InvoiceItemInline(admin.TabularInline):

    model = InvoiceItem

    extra = 1

    fields = [
        "description",
        "quantity",
        "unit_price",
        "tax_rate",
        "line_subtotal",
        "tax_amount",
        "line_total",
    ]

    readonly_fields = [
        "line_subtotal",
        "tax_amount",
        "line_total",
    ]


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):

    list_display = [
        "invoice_number",
        "vendor",
        "organization",
        "invoice_date",
        "due_date",
        "total_amount",
        "approval_status",
        "payment_status",
    ]

    list_filter = [
        "approval_status",
        "payment_status",
        "currency",
        "invoice_date",
    ]

    search_fields = [
        "invoice_number",
        "vendor__name",
        "organization__name",
    ]

    readonly_fields = [
        "id",
        "subtotal",
        "vat_total",
        "total_amount",
        "created_at",
        "updated_at",
    ]

    inlines = [
        InvoiceItemInline,
    ]

    ordering = [
        "-invoice_date",
    ]
