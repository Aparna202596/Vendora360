
from rest_framework import serializers

from .models import Vendor


class VendorSerializer(serializers.ModelSerializer):

    organization_name = serializers.CharField(
        source="organization.name",
        read_only=True,
    )

    created_by_email = serializers.EmailField(
        source="created_by.email",
        read_only=True,
    )

    class Meta:
        model = Vendor

        fields = [
            "id",
            "organization",
            "organization_name",
            "name",
            "registration_number",
            "tax_registration_number",
            "contact_person",
            "email",
            "phone_number",
            "address",
            "country",
            "payment_terms_days",
            "status",
            "created_by",
            "created_by_email",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "organization",
            "organization_name",
            "status",
            "created_by",
            "created_by_email",
            "created_at",
            "updated_at",
        ]
