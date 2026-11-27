from datetime import date
from decimal import Decimal

import pytest

from backend.app.schemas.purchase_order import PurchaseOrderExtraction
from backend.app.services.purchase_order_validation_service import (
    PurchaseOrderValidationError,
    validate_purchase_order,
)


def create_valid_purchase_order():
    return PurchaseOrderExtraction(
        po_number="PO-2026-101",
        supplier_name="Kaveri Distributors",
        order_date=date(2026, 1, 10),
        currency="EUR",
        total_amount=Decimal("2200.00"),
        line_items=[
            {
                "line_number": 1,
                "description": "Product A",
                "quantity": Decimal("100"),
                "unit_price": Decimal("12"),
                "line_total": Decimal("1200"),
            },
            {
                "line_number": 2,
                "description": "Product B",
                "quantity": Decimal("50"),
                "unit_price": Decimal("20"),
                "line_total": Decimal("1000"),
            },
        ],
    )


def test_valid_purchase_order():
    purchase_order = create_valid_purchase_order()

    validate_purchase_order(purchase_order)


def test_invalid_line_total():
    purchase_order = create_valid_purchase_order()
    purchase_order.line_items[0].line_total = Decimal("1100")

    with pytest.raises(
        PurchaseOrderValidationError,
        match="Line 1",
    ):
        validate_purchase_order(purchase_order)


def test_invalid_purchase_order_total():
    purchase_order = create_valid_purchase_order()
    purchase_order.total_amount = Decimal("2100")

    with pytest.raises(
        PurchaseOrderValidationError,
        match="total mismatch",
    ):
        validate_purchase_order(purchase_order)


def test_duplicate_line_numbers():
    purchase_order = create_valid_purchase_order()
    purchase_order.line_items[1].line_number = 1

    with pytest.raises(
        PurchaseOrderValidationError,
        match="Duplicate",
    ):
        validate_purchase_order(purchase_order)
