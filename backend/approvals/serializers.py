
from rest_framework import serializers

from .models import Approval


class ApprovalActionSerializer(serializers.Serializer):
    comments = serializers.CharField(
        required=False,
        allow_blank=True,
        max_length=2000,
    )


class ApprovalHistorySerializer(serializers.ModelSerializer):
    performed_by_email = serializers.EmailField(
        source="performed_by.email",
        read_only=True,
        allow_null=True,
    )

    action_display = serializers.CharField(
        source="get_action_display",
        read_only=True,
    )

    class Meta:
        model = Approval

        fields = [
            "id",
            "action",
            "action_display",
            "comments",
            "performed_by",
            "performed_by_email",
            "created_at",
        ]

        read_only_fields = fields
