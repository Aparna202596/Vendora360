from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    model = User

    list_display = (
        "email",
        "username",
        "role",
        "is_verified",
        "is_staff",
        "is_active",
    )

    list_filter = (
        "role",
        "is_verified",
        "is_staff",
        "is_active",
    )

    search_fields = (
        "email",
        "username",
        "phone_number",
    )

    ordering = ("email",)

    fieldsets = UserAdmin.fieldsets + (
        (
            "Vendora360 Information",
            {
                "fields": (
                    "role",
                    "phone_number",
                    "is_verified",
                )
            },
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Vendora360 Information",
            {
                "fields": (
                    "email",
                    "role",
                    "phone_number",
                    "is_verified",
                )
            },
        ),
    )