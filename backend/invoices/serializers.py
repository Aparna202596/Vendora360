from django.db import transaction
from rest_framework import serializers

from .models import Invoice, InvoiceItem
from vendors.models import Vendor


class InvoiceItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = InvoiceItem

        fields = [
            "id",
            "description",
            "quantity",
            "unit_price",
            "tax_rate",
            "line_subtotal",
            "tax_amount",
            "line_total",
        ]

        read_only_fields = [
            "id",
            "line_subtotal",
            "tax_amount",
            "line_total",
        ]

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Quantity must be greater than zero."
            )
        return value

    def validate_unit_price(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Unit price cannot be negative."
            )
        return value

    def validate_tax_rate(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError(
                "Tax rate must be between 0 and 100."
            )
        return value


class InvoiceSerializer(serializers.ModelSerializer):

    items = InvoiceItemSerializer(
        many=True,
        allow_empty=False,
    )

    vendor_name = serializers.CharField(
        source="vendor.name",
        read_only=True,
    )

    organization_name = serializers.CharField(
        source="organization.name",
        read_only=True,
    )

    class Meta:
        model = Invoice

        fields = [
            "id",
            "organization",
            "organization_name",
            "vendor",
            "vendor_name",
            "invoice_number",
            "invoice_date",
            "due_date",
            "currency",
            "description",
            "items",
            "subtotal",
            "vat_total",
            "total_amount",
            "approval_status",
            "payment_status",
            "created_by",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "organization",
            "organization_name",
            "vendor_name",
            "subtotal",
            "vat_total",
            "total_amount",
            "approval_status",
            "payment_status",
            "created_by",
            "created_at",
            "updated_at",
        ]


    def validate(self, attrs):

        # Only draft invoices can be modified.
        if (
            self.instance
            and self.instance.approval_status != Invoice.ApprovalStatus.DRAFT
        ):
            raise serializers.ValidationError(
                "Only draft invoices can be modified."
            )

        invoice_date = attrs.get(
            "invoice_date",
            getattr(self.instance, "invoice_date", None),
        )

        due_date = attrs.get(
            "due_date",
            getattr(self.instance, "due_date", None),
        )

        if invoice_date and due_date and due_date < invoice_date:
            raise serializers.ValidationError({
                "due_date": "Due date cannot be earlier than invoice date."
            })

        vendor = attrs.get(
            "vendor",
            getattr(self.instance, "vendor", None),
        )

        organization_id = self.context.get("organization_id")

        if vendor and organization_id:
            if str(vendor.organization_id) != str(organization_id):
                raise serializers.ValidationError({
                    "vendor": (
                        "This vendor does not belong to the selected organization."
                    )
                })

        return attrs

    @transaction.atomic
    def create(self, validated_data):

        items_data = validated_data.pop("items")

        invoice = Invoice.objects.create(**validated_data)

        for item_data in items_data:
            InvoiceItem.objects.create(
                invoice=invoice,
                **item_data,
            )

        invoice.refresh_from_db()

        return invoice

    def update(self, instance, validated_data):

        if "items" in validated_data:
            raise serializers.ValidationError({
                "items": (
                    "Invoice items cannot be modified through this endpoint. "
                    "A dedicated draft invoice editing workflow will be provided."
                )
            })

        return super().update(instance, validated_data)