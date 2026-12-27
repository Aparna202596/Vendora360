
from django.urls import path

from .views import (
    OrganizationVendorListCreateView,
    OrganizationVendorDetailView,
)


urlpatterns = [
    path(
        "organizations/<uuid:organization_id>/vendors/",
        OrganizationVendorListCreateView.as_view(),
        name="organization-vendor-list-create",
    ),

    path(
        "organizations/<uuid:organization_id>/vendors/<uuid:pk>/",
        OrganizationVendorDetailView.as_view(),
        name="organization-vendor-detail",
    ),
]
