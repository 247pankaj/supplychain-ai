from backend.tests.conftest import TestingSessionLocal
from backend.app.models.document import Document
from backend.app.models.invoice import Invoice
from backend.app.models.purchase_order import PurchaseOrder


def test_reconciliation_endpoint_returns_matched(client):
    db = TestingSessionLocal()

    try:
        invoice_document = Document(
            original_filename="invoice.pdf",
            file_hash="api-invoice-hash-001",
            storage_path="uploads/invoice.pdf",
            mime_type="application/pdf",
            file_size=1024,
            processing_status="uploaded",
        )

        po_document = Document(
            original_filename="purchase_order.pdf",
            file_hash="api-po-hash-001",
            storage_path="uploads/purchase_order.pdf",
            mime_type="application/pdf",
            file_size=1024,
            processing_status="uploaded",
        )

        db.add_all([invoice_document, po_document])
        db.flush()

        invoice = Invoice(
            document_id=invoice_document.id,
            invoice_number="INV-API-001",
            supplier_name="Kaveri Distributors",
            purchase_order_number="PO-API-001",
            currency="EUR",
            subtotal=1000.00,
            total_amount=1000.00,
        )

        purchase_order = PurchaseOrder(
            document_id=po_document.id,
            po_number="PO-API-001",
            supplier_name="Kaveri Distributors",
            currency="EUR",
            total_amount=1000.00,
        )

        db.add_all([invoice, purchase_order])
        db.commit()

        invoice_id = invoice.id

    finally:
        db.close()

    response = client.post(
        f"/reconciliation/invoices/{invoice_id}"
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "matched"
    assert result["invoice_id"] == invoice_id
    assert result["purchase_order_id"]
    assert result["discrepancies"] == []


def test_reconciliation_endpoint_returns_404_for_missing_invoice(client):
    response = client.post(
        "/reconciliation/invoices/non-existent-invoice-id"
    )

    assert response.status_code == 404
    assert "was not found" in response.json()["detail"]


def test_reconciliation_endpoint_returns_404_for_missing_purchase_order(client):
    db = TestingSessionLocal()

    try:
        document = Document(
            original_filename="invoice-no-po.pdf",
            file_hash="api-invoice-no-po-001",
            storage_path="uploads/invoice-no-po.pdf",
            mime_type="application/pdf",
            file_size=1024,
            processing_status="uploaded",
        )

        db.add(document)
        db.flush()

        invoice = Invoice(
            document_id=document.id,
            invoice_number="INV-API-002",
            supplier_name="Kaveri Distributors",
            purchase_order_number="PO-DOES-NOT-EXIST",
            currency="EUR",
            total_amount=500.00,
        )

        db.add(invoice)
        db.commit()

        invoice_id = invoice.id

    finally:
        db.close()

    response = client.post(
        f"/reconciliation/invoices/{invoice_id}"
    )

    assert response.status_code == 404
    assert "Purchase Order" in response.json()["detail"]
