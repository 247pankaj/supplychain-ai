from datetime import date
from decimal import Decimal

from backend.app.schemas.invoice import (
    InvoiceExtraction,
    InvoiceLineItem,
)


def test_invoice_extraction_schema():
    invoice = InvoiceExtraction(
        invoice_number="INV-2026-001",
        invoice_date=date(2026, 1, 15),
        supplier_name="Kaveri Distributors",
        purchase_order_number="PO-2026-101",
        currency="EUR",
        line_items=[
            InvoiceLineItem(
                description="Product A",
                quantity=Decimal("100"),
                unit_price=Decimal("12.00"),
                line_total=Decimal("1200.00"),
            )
        ],
        total_amount=Decimal("1200.00"),
    )

    assert invoice.invoice_number == "INV-2026-001"
    assert invoice.currency == "EUR"
    assert invoice.line_items[0].quantity == Decimal("100")
    assert invoice.total_amount == Decimal("1200.00")