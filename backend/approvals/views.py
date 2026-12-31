from invoices.models import Invoice
from django.core.exceptions import (
    PermissionDenied as DjangoPermissionDenied,
    ValidationError as DjangoValidationError,
)

from rest_framework import status
from rest_framework.exceptions import (
    PermissionDenied,
    ValidationError,
)
from rest_framework.response import Response
from rest_framework.views import APIView

from organizations.permissions import IsActiveOrganizationMember

from .models import Approval
from .serializers import (
    ApprovalActionSerializer,
    ApprovalHistorySerializer,
)
from .services import process_approval


class OrganizationInvoiceApprovalActionView(APIView):

    permission_classes = [
        IsActiveOrganizationMember,
    ]

    action = None

    def post(self, request, organization_id, invoice_id):

        # Validate request data.
        input_serializer = ApprovalActionSerializer(
            data=request.data
        )

        input_serializer.is_valid(raise_exception=True)

        comments = input_serializer.validated_data.get(
            "comments",
            "",
        )

        try:
            approval = process_approval(
                organization_id=organization_id,
                invoice_id=invoice_id,
                performed_by=request.user,
                action=self.action,
                comments=comments,
            )

        except DjangoPermissionDenied as exc:
            raise PermissionDenied(str(exc))

        except DjangoValidationError as exc:
            raise ValidationError(exc.messages)

        output_serializer = ApprovalHistorySerializer(
            approval
        )

        return Response(
            output_serializer.data,
            status=status.HTTP_201_CREATED,
        )


class SubmitInvoiceApprovalView(
    OrganizationInvoiceApprovalActionView
):
    action = Approval.Action.SUBMITTED


class StartInvoiceReviewView(
    OrganizationInvoiceApprovalActionView
):
    action = Approval.Action.UNDER_REVIEW


class ApproveInvoiceView(
    OrganizationInvoiceApprovalActionView
):
    action = Approval.Action.APPROVED


class RejectInvoiceView(
    OrganizationInvoiceApprovalActionView
):
    action = Approval.Action.REJECTED



class OrganizationInvoiceApprovalHistoryView(APIView):

    permission_classes = [
        IsActiveOrganizationMember,
    ]

    def get(self, request, organization_id, invoice_id):

        invoice = Invoice.objects.filter(
            id=invoice_id,
            organization_id=organization_id,
        ).first()

        if invoice is None:
            raise ValidationError(
                "Invoice not found in this organization."
            )

        approvals = Approval.objects.filter(
            organization_id=organization_id,
            invoice_id=invoice.id,
        ).select_related(
            "performed_by",
        ).order_by(
            "created_at",
        )

        serializer = ApprovalHistorySerializer(
            approvals,
            many=True,
        )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )
