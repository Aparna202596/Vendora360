from django.contrib import admin

from .models import Approval


@admin.register(Approval)
class ApprovalAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "invoice",
        "organization",
        "action",
        "performed_by",
        "created_at",
    )

    list_filter = (
        "action",
        "created_at",
    )

    search_fields = (
        "invoice__invoice_number",
        "organization__name",
        "performed_by__email",
        "comments",
    )

    readonly_fields = (
        "organization",
        "invoice",
        "performed_by",
        "action",
        "comments",
        "created_at",
    )

    ordering = ("-created_at",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False