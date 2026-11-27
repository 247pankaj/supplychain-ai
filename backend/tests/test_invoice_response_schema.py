from datetime import date
from decimal import Decimal

from backend.app.schemas.invoice import (
    InvoiceLineItemResponse,
    InvoiceResponse,
    InvoiceProcessResponse,
    InvoiceListResponse,
)


def test_invoice_response_schema():
    invoice = InvoiceResponse(
        id="invoice-123",
        document_id="document-123",
        invoice_number="INV-2026-001",
        invoice_date=date(2026, 1, 15),
        supplier_name="Kaveri Distributors",
        currency="EUR",
        subtotal=Decimal("2200.00"),
        tax_amount=Decimal("0.00"),
        total_amount=Decimal("2200.00"),
        line_items=[
            InvoiceLineItemResponse(
                id="line-123",
                line_number=1,
                description="Product A",
                quantity=Decimal("100"),
                unit_price=Decimal("12.00"),
                line_total=Decimal("1200.00"),
            )
        ],
    )

    assert invoice.invoice_number == "INV-2026-001"
    assert invoice.total_amount == Decimal("2200.00")
    assert len(invoice.line_items) == 1


def test_invoice_process_response_schema():
    invoice = InvoiceResponse(
        id="invoice-123",
        document_id="document-123",
        invoice_number="INV-2026-001",
    )

    result = InvoiceProcessResponse(
        invoice=invoice,
        validation_errors=[],
        processing_status="completed",
        message="Invoice processed successfully",
    )

    assert result.processing_status == "completed"
    assert result.validation_errors == []


def test_invoice_list_response_schema():
    result = InvoiceListResponse(
        total=1,
        invoices=[
            InvoiceResponse(
                id="invoice-123",
                document_id="document-123",
                invoice_number="INV-2026-001",
            )
        ],
    )

    assert result.total == 1
    assert len(result.invoices) == 1
