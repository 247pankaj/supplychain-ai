from decimal import Decimal

from backend.app.schemas.invoice import (
    InvoiceExtraction,
    InvoiceLineItem,
)
from backend.app.services.invoice_validation_service import validate_invoice


def create_valid_invoice():
    return InvoiceExtraction(
        invoice_number="INV-2026-001",
        supplier_name="Kaveri Distributors",
        currency="EUR",
        line_items=[
            InvoiceLineItem(
                description="Product A",
                quantity=Decimal("100"),
                unit_price=Decimal("12.00"),
                line_total=Decimal("1200.00"),
            ),
            InvoiceLineItem(
                description="Product B",
                quantity=Decimal("50"),
                unit_price=Decimal("20.00"),
                line_total=Decimal("1000.00"),
            ),
        ],
        subtotal=Decimal("2200.00"),
        tax_amount=Decimal("0.00"),
        total_amount=Decimal("2200.00"),
    )


def test_valid_invoice_has_no_errors():
    invoice = create_valid_invoice()

    errors = validate_invoice(invoice)

    assert errors == []


def test_invalid_line_total_is_detected():
    invoice = create_valid_invoice()

    invoice.line_items[0].line_total = Decimal("1100.00")

    errors = validate_invoice(invoice)

    assert any("Line 1" in error for error in errors)


def test_invalid_subtotal_is_detected():
    invoice = create_valid_invoice()

    invoice.subtotal = Decimal("2100.00")

    errors = validate_invoice(invoice)

    assert any("Subtotal mismatch" in error for error in errors)


def test_invalid_grand_total_is_detected():
    invoice = create_valid_invoice()

    invoice.total_amount = Decimal("2300.00")

    errors = validate_invoice(invoice)

    assert any("Grand total mismatch" in error for error in errors)
