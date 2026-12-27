
from rest_framework import generics
from rest_framework.exceptions import PermissionDenied

from organizations.models import Membership, Organization
from organizations.permissions import IsActiveOrganizationMember

from .models import Vendor
from .serializers import VendorSerializer


class OrganizationVendorListCreateView(generics.ListCreateAPIView):

    serializer_class = VendorSerializer
    permission_classes = [IsActiveOrganizationMember]

    def get_queryset(self):
        return Vendor.objects.filter(
            organization_id=self.kwargs["organization_id"]
        ).select_related(
            "organization",
            "created_by",
        )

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
                "You are not authorized to register vendors."
            )

        serializer.save(
            organization=organization,
            created_by=self.request.user,
        )



class OrganizationVendorDetailView(generics.RetrieveUpdateDestroyAPIView):

    serializer_class = VendorSerializer
    permission_classes = [IsActiveOrganizationMember]

    def get_queryset(self):
        return Vendor.objects.filter(
            organization_id=self.kwargs["organization_id"]
        ).select_related(
            "organization",
            "created_by",
        )

    def check_permissions(self, request):
        super().check_permissions(request)

        if request.method in ["PUT", "PATCH", "DELETE"]:

            membership = Membership.objects.filter(
                user=request.user,
                organization_id=self.kwargs["organization_id"],
                is_active=True,
            ).first()

            if not membership or membership.role not in [
                Membership.Role.COMPANY_ADMIN,
                Membership.Role.FINANCE_MANAGER,
            ]:
                raise PermissionDenied(
                    "You are not authorized to modify or delete vendors."
                )

