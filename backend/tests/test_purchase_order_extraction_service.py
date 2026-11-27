from pathlib import Path
from decimal import Decimal

from backend.app.services.purchase_order_extraction_service import (
    extract_purchase_order,
)

import pytest

from backend.app.services.purchase_order_extraction_service import (
    PurchaseOrderExtractionError,
)

SAMPLE_FILE = (
    Path(__file__).resolve().parents[2]
    / "sample_documents"
    / "sample_purchase_order.xlsx"
)


def test_extract_sample_purchase_order():
    purchase_order = extract_purchase_order(str(SAMPLE_FILE))

    assert purchase_order.po_number == "PO-2026-101"
    assert purchase_order.supplier_name == "Kaveri Distributors"
    assert purchase_order.currency == "EUR"
    assert purchase_order.total_amount == Decimal("2200.00")

    assert len(purchase_order.line_items) == 2

    assert purchase_order.line_items[0].description == "Product A"
    assert purchase_order.line_items[0].quantity == Decimal("100")
    assert purchase_order.line_items[0].unit_price == Decimal("12")
    assert purchase_order.line_items[0].line_total == Decimal("1200")

def test_missing_purchase_order_file():
    with pytest.raises(FileNotFoundError):
        extract_purchase_order("missing_purchase_order.xlsx")


def test_unsupported_file_format(tmp_path):
    file_path = tmp_path / "purchase_order.pdf"
    file_path.write_text("not an Excel file")

    with pytest.raises(PurchaseOrderExtractionError):
        extract_purchase_order(str(file_path))


def test_invalid_purchase_order_file(tmp_path):
    from openpyxl import Workbook

    file_path = tmp_path / "invalid_purchase_order.xlsx"

    workbook = Workbook()
    workbook.active["A1"] = "Invalid workbook"
    workbook.save(file_path)
    workbook.close()

    with pytest.raises(PurchaseOrderExtractionError):
        extract_purchase_order(str(file_path))