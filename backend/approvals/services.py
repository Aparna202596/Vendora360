
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from organizations.models import Membership
from invoices.models import Invoice

from .models import Approval


SUBMISSION_ROLES = {
    Membership.Role.COMPANY_ADMIN,
    Membership.Role.FINANCE_MANAGER,
    Membership.Role.FINANCE_STAFF,
}

REVIEW_ROLES = {
    Membership.Role.COMPANY_ADMIN,
    Membership.Role.FINANCE_MANAGER,
}

DECISION_ROLES = {
    Membership.Role.COMPANY_ADMIN,
    Membership.Role.FINANCE_MANAGER,
}


@transaction.atomic
def process_approval(
    *,
    organization_id,
    invoice_id,
    performed_by,
    action,
    comments="",
):
    """
    Process an invoice approval workflow action.

    Invoice status updates and approval history creation
    are committed together in one database transaction.
    """

    invoice = (
        Invoice.objects
        .select_for_update()
        .filter(
            id=invoice_id,
            organization_id=organization_id,
        )
        .first()
    )

    if invoice is None:
        raise ValidationError(
            "Invoice not found in this organization."
        )

    membership = Membership.objects.filter(
        organization_id=organization_id,
        user=performed_by,
        is_active=True,
    ).first()

    if membership is None:
        raise PermissionDenied(
            "You are not an active member of this organization."
        )

    transitions = {
        Approval.Action.SUBMITTED: (
            Invoice.ApprovalStatus.DRAFT,
            Invoice.ApprovalStatus.SUBMITTED,
            SUBMISSION_ROLES,
        ),
        Approval.Action.UNDER_REVIEW: (
            Invoice.ApprovalStatus.SUBMITTED,
            Invoice.ApprovalStatus.UNDER_REVIEW,
            REVIEW_ROLES,
        ),
        Approval.Action.APPROVED: (
            Invoice.ApprovalStatus.UNDER_REVIEW,
            Invoice.ApprovalStatus.APPROVED,
            DECISION_ROLES,
        ),
        Approval.Action.REJECTED: (
            Invoice.ApprovalStatus.UNDER_REVIEW,
            Invoice.ApprovalStatus.REJECTED,
            DECISION_ROLES,
        ),
    }

    transition = transitions.get(action)

    if transition is None:
        raise ValidationError("Invalid approval action.")

    required_status, new_status, allowed_roles = transition

    if membership.role not in allowed_roles:
        raise PermissionDenied(
            "Your organization role cannot perform this action."
        )

    if invoice.approval_status != required_status:
        raise ValidationError(
            f"Invoice must be {required_status} before this action."
        )

    invoice.approval_status = new_status
    invoice.save(
        update_fields=["approval_status", "updated_at"]
    )

    approval = Approval.objects.create(
        organization_id=organization_id,
        invoice=invoice,
        performed_by=performed_by,
        action=action,
        comments=comments,
    )

    return approval
