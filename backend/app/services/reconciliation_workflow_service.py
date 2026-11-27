from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.app.models.invoice import Invoice
from backend.app.models.purchase_order import PurchaseOrder
from backend.app.schemas.reconciliation import ReconciliationResult
from backend.app.services.reconciliation_service import (
    reconcile_invoice_with_purchase_order,
)


class ReconciliationWorkflowError(Exception):
    """Raised when reconciliation cannot be performed."""


class InvoiceNotFoundError(ReconciliationWorkflowError):
    """Raised when the requested invoice does not exist."""


class PurchaseOrderNotFoundError(ReconciliationWorkflowError):
    """Raised when the invoice's Purchase Order cannot be found."""


def reconcile_invoice(
    db: Session,
    invoice_id: str,
) -> ReconciliationResult:
    """Load an invoice and its Purchase Order, then reconcile them."""

    invoice = db.scalar(
        select(Invoice)
        .options(selectinload(Invoice.line_items))
        .where(Invoice.id == invoice_id)
    )

    if invoice is None:
        raise InvoiceNotFoundError(
            f"Invoice '{invoice_id}' was not found."
        )

    if not invoice.purchase_order_number:
        raise PurchaseOrderNotFoundError(
            "Invoice does not contain a Purchase Order number."
        )

    purchase_order = db.scalar(
        select(PurchaseOrder)
        .options(selectinload(PurchaseOrder.line_items))
        .where(
            PurchaseOrder.po_number == invoice.purchase_order_number
        )
    )

    if purchase_order is None:
        raise PurchaseOrderNotFoundError(
            f"Purchase Order '{invoice.purchase_order_number}' was not found."
        )

    return reconcile_invoice_with_purchase_order(
        invoice,
        purchase_order,
    )
