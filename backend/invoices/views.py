from rest_framework import generics
from rest_framework.exceptions import PermissionDenied

from organizations.models import Membership, Organization
from organizations.permissions import IsActiveOrganizationMember

from .models import Invoice
from .serializers import InvoiceSerializer


class OrganizationInvoiceListCreateView(generics.ListCreateAPIView):

    serializer_class = InvoiceSerializer

    permission_classes = [
        IsActiveOrganizationMember,
    ]

    def get_queryset(self):

        return Invoice.objects.filter(
            organization_id=self.kwargs["organization_id"]
        ).select_related(
            "organization",
            "vendor",
            "created_by",
        ).prefetch_related(
            "items",
        )

    def get_serializer_context(self):

        context = super().get_serializer_context()

        context["organization_id"] = self.kwargs["organization_id"]

        return context

    def perform_create(self, serializer):

        organization = Organization.objects.get(
            id=self.kwargs["organization_id"],
            is_active=True,
        )

        membership = Membership.objects.get(
            user=self.request.user,
            organization=organization,
            is_active=True,
        )

        if membership.role not in [
            Membership.Role.COMPANY_ADMIN,
            Membership.Role.FINANCE_MANAGER,
            Membership.Role.FINANCE_STAFF,
        ]:
            raise PermissionDenied(
                "You are not authorized to create invoices."
            )

        serializer.save(
            organization=organization,
            created_by=self.request.user,
        )


class OrganizationInvoiceDetailView(generics.RetrieveUpdateAPIView):

    serializer_class = InvoiceSerializer
    permission_classes = [
        IsActiveOrganizationMember,
    ]
    def get_object(self):
        invoice = super().get_object()

        if self.request.method in ["PUT", "PATCH"]:

            if invoice.approval_status != Invoice.ApprovalStatus.DRAFT:
                raise PermissionDenied(
                    "Only draft invoices can be modified."
                )

        return invoice

    def get_queryset(self):

        return Invoice.objects.filter(
            organization_id=self.kwargs["organization_id"]
        ).select_related(
            "organization",
            "vendor",
            "created_by",
        ).prefetch_related(
            "items",
        )

    def get_serializer_context(self):

        context = super().get_serializer_context()

        context["organization_id"] = self.kwargs["organization_id"]

        return context

    def check_permissions(self, request):

        super().check_permissions(request)

        if request.method in ["PUT", "PATCH"]:

            membership = Membership.objects.filter(
                user=request.user,
                organization_id=self.kwargs["organization_id"],
                is_active=True,
            ).first()

            if not membership or membership.role not in [
                Membership.Role.COMPANY_ADMIN,
                Membership.Role.FINANCE_MANAGER,
                Membership.Role.FINANCE_STAFF,
            ]:
                raise PermissionDenied(
                    "You are not authorized to modify invoices."
                )