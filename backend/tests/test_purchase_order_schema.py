from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from backend.app.schemas.purchase_order import (
    PurchaseOrderExtraction,
    PurchaseOrderLineItem,
)


def test_valid_purchase_order():
    purchase_order = PurchaseOrderExtraction(
        po_number="PO-2026-101",
        supplier_name="Kaveri Distributors",
        order_date=date(2026, 1, 10),
        currency="EUR",
        total_amount=Decimal("2200.00"),
        line_items=[
            PurchaseOrderLineItem(
                line_number=1,
                description="Product A",
                quantity=Decimal("100"),
                unit_price=Decimal("12"),
                line_total=Decimal("1200"),
            ),
            PurchaseOrderLineItem(
                line_number=2,
                description="Product B",
                quantity=Decimal("50"),
                unit_price=Decimal("20"),
                line_total=Decimal("1000"),
            ),
        ],
    )

    assert purchase_order.po_number == "PO-2026-101"
    assert purchase_order.total_amount == Decimal("2200.00")
    assert len(purchase_order.line_items) == 2


def test_purchase_order_rejects_negative_quantity():
    with pytest.raises(ValidationError):
        PurchaseOrderLineItem(
            line_number=1,
            description="Product A",
            quantity=Decimal("-1"),
            unit_price=Decimal("12"),
            line_total=Decimal("12"),
        )


def test_purchase_order_requires_line_items():
    with pytest.raises(ValidationError):
        PurchaseOrderExtraction(
            po_number="PO-2026-101",
            supplier_name="Kaveri Distributors",
            order_date=date(2026, 1, 10),
            currency="EUR",
            total_amount=Decimal("2200"),
            line_items=[],
        )
