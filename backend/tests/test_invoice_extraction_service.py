from datetime import date
from decimal import Decimal

import pytest

from backend.app.services.invoice_extraction_service import (
    RegexInvoiceExtractor,
)


@pytest.fixture
def extractor():
    return RegexInvoiceExtractor()


def test_extract_invoice_fields(extractor):
    invoice_text = """
    Invoice Number: INV-2026-001
    Invoice Date: 15 January 2026
    Due Date: 15 February 2026
    Supplier: Kaveri Distributors
    Purchase Order: PO-2026-101
    Currency: EUR

    Steel Components 10 25.00 250.00

    Subtotal: 250.00
    Tax: 52.50
    Grand Total: 302.50
    """

    result = extractor.extract(invoice_text)

    assert result.invoice_number == "INV-2026-001"
    assert result.invoice_date == date(2026, 1, 15)
    assert result.due_date == date(2026, 2, 15)
    assert result.supplier_name == "Kaveri Distributors"
    assert result.purchase_order_number == "PO-2026-101"
    assert result.currency == "EUR"
    assert result.subtotal == Decimal("250.00")
    assert result.tax_amount == Decimal("52.50")
    assert result.total_amount == Decimal("302.50")

    assert len(result.line_items) == 1
    assert result.line_items[0].description == "Steel Components"
    assert result.line_items[0].quantity == Decimal("10")
    assert result.line_items[0].unit_price == Decimal("25.00")
    assert result.line_items[0].line_total == Decimal("250.00")


def test_extract_rejects_empty_text(extractor):
    with pytest.raises(ValueError, match="cannot be empty"):
        extractor.extract("")


def test_extract_rejects_whitespace(extractor):
    with pytest.raises(ValueError, match="cannot be empty"):
        extractor.extract("   ")
