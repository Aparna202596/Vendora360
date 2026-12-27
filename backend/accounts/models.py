
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    class Role(models.TextChoices):
        SUPER_ADMIN = "SUPER_ADMIN", "Super Admin"
        COMPANY_ADMIN = "COMPANY_ADMIN", "Company Admin"
        FINANCE_MANAGER = "FINANCE_MANAGER", "Finance Manager"
        FINANCE_STAFF = "FINANCE_STAFF", "Finance Staff"
        VENDOR = "VENDOR", "Vendor"
        AUDITOR = "AUDITOR", "Auditor"

    email = models.EmailField(unique=True)

    role = models.CharField(
        max_length=30,
        choices=Role.choices,
        default=Role.VENDOR,
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True,
    )

    is_verified = models.BooleanField(default=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.email
