from rest_framework.permissions import BasePermission

from .models import Membership, Organization


class IsActiveOrganizationMember(BasePermission):
    """
    Allows access only to users with an active
    membership in the requested organization.
    """

    message = "You do not have access to this organization."

    def has_permission(self, request, view):

        if not request.user or not request.user.is_authenticated:
            return False

        organization_id = view.kwargs.get("organization_id")

        if not organization_id:
            return False

        organization_exists = Organization.objects.filter(
            id=organization_id,
            is_active=True,
        ).exists()

        if not organization_exists:
            return False

        return Membership.objects.filter(
            user=request.user,
            organization_id=organization_id,
            is_active=True,
            organization__is_active=True,
        ).exists()