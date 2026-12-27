from django.contrib import admin
from .models import Organization, Membership


class MembershipInline(admin.TabularInline):
    model = Membership
    extra = 1


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "registration_number",
        "tax_registration_number",
        "email",
        "country",
        "is_active",
        "created_at",
    )

    list_filter = (
        "country",
        "is_active",
    )

    search_fields = (
        "name",
        "registration_number",
        "tax_registration_number",
        "email",
    )

    readonly_fields = (
        "id",
        "created_at",
        "updated_at",
    )

    inlines = [MembershipInline]


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "organization",
        "role",
        "is_active",
        "joined_at",
    )

    list_filter = (
        "role",
        "is_active",
        "organization",
    )

    search_fields = (
        "user__email",
        "organization__name",
    )

    readonly_fields = (
        "id",
        "joined_at",
        "updated_at",
    )
