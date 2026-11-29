import pytest

from backend.app.models.invoice import Invoice
from backend.app.services.reconciliation_workflow_service import (
    reconcile_invoice,
    InvoiceNotFoundError,
    PurchaseOrderNotFoundError,
)

from backend.app.models.document import Document
from backend.app.models.purchase_order import PurchaseOrder

def test_invoice_not_found(db_session):
    with pytest.raises(InvoiceNotFoundError):
        reconcile_invoice(db_session, "nonexistent-invoice")



def test_purchase_order_not_found(db_session):
    document = Document(
        original_filename="test_invoice.pdf",
        file_hash="test-hash-workflow-123",
        storage_path="uploads/test_invoice.pdf",
        mime_type="application/pdf",
        file_size=1024,
        processing_status="uploaded",
    )

    db_session.add(document)
    db_session.flush()

    invoice = Invoice(
        document_id=document.id,
        invoice_number="INV-2026-001",
        supplier_name="Kaveri Distributors",
        purchase_order_number="PO-2026-101",
        currency="EUR",
    )

    db_session.add(invoice)
    db_session.commit()

    with pytest.raises(PurchaseOrderNotFoundError):
        reconcile_invoice(db_session, invoice.id)


def test_successful_reconciliation(db_session):
    document = Document(
        original_filename="invoice.pdf",
        file_hash="workflow-invoice-hash",
        storage_path="uploads/invoice.pdf",
        mime_type="application/pdf",
        file_size=1024,
    )

    po_document = Document(
        original_filename="purchase_order.xlsx",
        file_hash="workflow-po-hash",
        storage_path="uploads/purchase_order.xlsx",
        mime_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        file_size=1024,
    )

    db_session.add_all([document, po_document])
    db_session.flush()

    invoice = Invoice(
        document_id=document.id,
        invoice_number="INV-2026-001",
        supplier_name="Kaveri Distributors",
        purchase_order_number="PO-2026-101",
        currency="EUR",
        subtotal=2200,
        total_amount=2200,
    )

    purchase_order = PurchaseOrder(
        document_id=po_document.id,
        po_number="PO-2026-101",
        supplier_name="Kaveri Distributors",
        currency="EUR",
        total_amount=2200,
    )

    db_session.add_all([invoice, purchase_order])
    db_session.commit()

    result = reconcile_invoice(db_session, invoice.id)

    assert result.status == "matched"
    assert result.invoice_id == invoice.id
    assert result.purchase_order_id == purchase_order.id
    assert result.discrepancies == []
