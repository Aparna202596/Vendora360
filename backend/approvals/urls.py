
from django.urls import path

from .views import (
    SubmitInvoiceApprovalView,
    StartInvoiceReviewView,
    ApproveInvoiceView,
    RejectInvoiceView,
)


urlpatterns = [
    path(
        "organizations/<uuid:organization_id>/invoices/<uuid:invoice_id>/submit/",
        SubmitInvoiceApprovalView.as_view(),
        name="invoice-submit",
    ),
    path(
        "organizations/<uuid:organization_id>/invoices/<uuid:invoice_id>/review/",
        StartInvoiceReviewView.as_view(),
        name="invoice-start-review",
    ),
    path(
        "organizations/<uuid:organization_id>/invoices/<uuid:invoice_id>/approve/",
        ApproveInvoiceView.as_view(),
        name="invoice-approve",
    ),
    path(
        "organizations/<uuid:organization_id>/invoices/<uuid:invoice_id>/reject/",
        RejectInvoiceView.as_view(),
        name="invoice-reject",
    ),
]
