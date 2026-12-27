from django.urls import path

from .views import (
    OrganizationInvoiceListCreateView,
    OrganizationInvoiceDetailView,
)


urlpatterns = [

    path(
        "organizations/<uuid:organization_id>/invoices/",
        OrganizationInvoiceListCreateView.as_view(),
        name="organization-invoice-list-create",
    ),

    path(
        "organizations/<uuid:organization_id>/invoices/<uuid:pk>/",
        OrganizationInvoiceDetailView.as_view(),
        name="organization-invoice-detail",
    ),

]