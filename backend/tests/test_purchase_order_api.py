from pathlib import Path

from backend.app.models import Document, PurchaseOrder, PurchaseOrderLineItem
from backend.tests.conftest import TestingSessionLocal


def test_process_purchase_order_successfully(client):
    sample_file = Path("sample_documents/sample_purchase_order.xlsx")

    # 1. Upload the sample Purchase Order.
    with sample_file.open("rb") as excel_file:
        upload_response = client.post(
            "/documents/upload",
            files={
                "file": (
                    "sample_purchase_order.xlsx",
                    excel_file,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )

    assert upload_response.status_code == 201
    document_id = upload_response.json()["id"]

    # 2. Process the uploaded Purchase Order.
    process_response = client.post(
        f"/purchase-orders/documents/{document_id}/process-purchase-order"
    )

    assert process_response.status_code == 200

    result = process_response.json()
    purchase_order = result["purchase_order"]

    # 3. Verify extracted Purchase Order data.
    assert purchase_order["document_id"] == document_id
    assert purchase_order["po_number"] == "PO-2026-101"
    assert purchase_order["supplier_name"] == "Kaveri Distributors"
    assert purchase_order["currency"] == "EUR"
    assert purchase_order["total_amount"] == "2200.00"

    assert len(purchase_order["line_items"]) == 2

    assert purchase_order["line_items"][0]["description"] == "Product A"
    assert purchase_order["line_items"][1]["description"] == "Product B"

    assert result["message"] == "Purchase order processed successfully."

    # 4. Verify persistence in the test database.
    db = TestingSessionLocal()

    try:
        saved_document = db.get(Document, document_id)
        saved_purchase_order = db.get(
            PurchaseOrder, purchase_order["id"]
        )

        assert saved_document is not None
        assert saved_document.processing_status == "processed"

        assert saved_purchase_order is not None
        assert saved_purchase_order.po_number == "PO-2026-101"

        saved_line_items = (
            db.query(PurchaseOrderLineItem)
            .filter(
                PurchaseOrderLineItem.purchase_order_id
                == saved_purchase_order.id
            )
            .order_by(PurchaseOrderLineItem.line_number)
            .all()
        )

        assert len(saved_line_items) == 2
        assert saved_line_items[0].line_total == 1200
        assert saved_line_items[1].line_total == 1000

    finally:
        db.close()



def test_process_nonexistent_document_returns_404(client):
    response = client.post(
        "/purchase-orders/documents/"
        "00000000-0000-0000-0000-000000000000/"
        "process-purchase-order"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."


def test_process_pdf_as_purchase_order_returns_400(client):
    sample_pdf = Path("sample_documents/sample_invoice.pdf")

    with sample_pdf.open("rb") as pdf_file:
        upload_response = client.post(
            "/documents/upload",
            files={
                "file": (
                    "sample_invoice.pdf",
                    pdf_file,
                    "application/pdf",
                )
            },
        )

    assert upload_response.status_code == 201

    document_id = upload_response.json()["id"]

    response = client.post(
        f"/purchase-orders/documents/{document_id}/process-purchase-order"
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Document is not a supported Excel workbook."
    )
  

def test_process_purchase_order_twice_returns_409(client):
    sample_file = Path("sample_documents/sample_purchase_order.xlsx")

    with sample_file.open("rb") as excel_file:
        upload_response = client.post(
            "/documents/upload",
            files={
                "file": (
                    "sample_purchase_order.xlsx",
                    excel_file,
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                )
            },
        )

    assert upload_response.status_code == 201
    document_id = upload_response.json()["id"]

    # First processing should succeed.
    first_response = client.post(
        f"/purchase-orders/documents/{document_id}/process-purchase-order"
    )

    assert first_response.status_code == 200

    # Second processing of the same document should fail.
    second_response = client.post(
        f"/purchase-orders/documents/{document_id}/process-purchase-order"
    )

    assert second_response.status_code == 409
