
from django.contrib import admin

from .models import Vendor


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "organization",
        "email",
        "tax_registration_number",
        "status",
        "country",
        "created_at",
    )

    list_filter = (
        "status",
        "country",
        "organization",
    )

    search_fields = (
        "name",
        "email",
        "registration_number",
        "tax_registration_number",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )

    ordering = ("name",)

