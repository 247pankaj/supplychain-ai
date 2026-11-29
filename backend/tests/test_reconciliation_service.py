from decimal import Decimal
from types import SimpleNamespace

from backend.app.services.reconciliation_service import (
    reconcile_invoice_with_purchase_order,
)


def create_invoice(**overrides):
    data = {
        "id": "invoice-123",
        "supplier_name": "Kaveri Distributors",
        "purchase_order_number": "PO-2026-101",
        "currency": "EUR",
        "subtotal": Decimal("2200.00"),
        "total_amount": Decimal("2200.00"),
        "line_items": [
            SimpleNamespace(
                description="Product A",
                quantity=Decimal("100"),
                unit_price=Decimal("12.00"),
                line_total=Decimal("1200.00"),
            ),
            SimpleNamespace(
                description="Product B",
                quantity=Decimal("50"),
                unit_price=Decimal("20.00"),
                line_total=Decimal("1000.00"),
            ),
        ],
    }
    data.update(overrides)
    return SimpleNamespace(**data)


def create_purchase_order(**overrides):
    data = {
        "id": "po-123",
        "po_number": "PO-2026-101",
        "supplier_name": "Kaveri Distributors",
        "currency": "EUR",
        "total_amount": Decimal("2200.00"),
        "line_items": [
            SimpleNamespace(
                description="Product A",
                quantity=Decimal("100"),
                unit_price=Decimal("12.00"),
                line_total=Decimal("1200.00"),
            ),
            SimpleNamespace(
                description="Product B",
                quantity=Decimal("50"),
                unit_price=Decimal("20.00"),
                line_total=Decimal("1000.00"),
            ),
        ],
    }
    data.update(overrides)
    return SimpleNamespace(**data)


def test_matching_invoice_and_purchase_order():
    result = reconcile_invoice_with_purchase_order(
        create_invoice(),
        create_purchase_order(),
    )

    assert result.status == "matched"
    assert result.discrepancies == []


def test_supplier_name_mismatch():
    invoice = create_invoice(supplier_name="Different Supplier")

    result = reconcile_invoice_with_purchase_order(
        invoice,
        create_purchase_order(),
    )

    assert result.status == "mismatched"
    assert any(
        item.field == "supplier_name"
        for item in result.discrepancies
    )


def test_quantity_mismatch():
    invoice = create_invoice()
    invoice.line_items[0].quantity = Decimal("120")

    result = reconcile_invoice_with_purchase_order(
        invoice,
        create_purchase_order(),
    )

    assert result.status == "mismatched"
    assert any(
        item.field == "quantity"
        for item in result.discrepancies
    )


def test_missing_invoice_line_item():
    invoice = create_invoice()
    invoice.line_items = invoice.line_items[:1]

    result = reconcile_invoice_with_purchase_order(
        invoice,
        create_purchase_order(),
    )

    assert result.status == "mismatched"
    assert any(
        item.field == "line_item"
        and "missing from the invoice" in item.description
        for item in result.discrepancies
    )


def test_description_matching_ignores_case_and_whitespace():
    invoice = create_invoice()
    invoice.line_items[0].description = "  PRODUCT   A  "

    result = reconcile_invoice_with_purchase_order(
        invoice,
        create_purchase_order(),
    )

    assert result.status == "matched"


def test_unit_price_mismatch():
    invoice = create_invoice()
    invoice.line_items[0].unit_price = Decimal("15.00")

    result = reconcile_invoice_with_purchase_order(
        invoice,
        create_purchase_order(),
    )

    assert result.status == "mismatched"
    assert any(item.field == "unit_price" for item in result.discrepancies)


def test_currency_mismatch():
    invoice = create_invoice(currency="USD")

    result = reconcile_invoice_with_purchase_order(
        invoice,
        create_purchase_order(),
    )

    assert result.status == "mismatched"
    assert any(item.field == "currency" for item in result.discrepancies)



def test_invoice_with_vat_matches_purchase_order_subtotal():
    invoice = create_invoice(
        subtotal=Decimal("1340.00"),
        total_amount=Decimal("1621.40"),
    )

    purchase_order = create_purchase_order(
        total_amount=Decimal("1340.00"),
    )

    result = reconcile_invoice_with_purchase_order(
        invoice,
        purchase_order,
    )

    assert result.status == "matched"
    assert result.discrepancies == []


def test_subtotal_mismatch():
    invoice = create_invoice(
        subtotal=Decimal("1500.00"),
        total_amount=Decimal("1815.00"),
    )

    purchase_order = create_purchase_order(
        total_amount=Decimal("1340.00"),
    )

    result = reconcile_invoice_with_purchase_order(
        invoice,
        purchase_order,
    )

    assert result.status == "mismatched"
    assert any(
        item.field == "subtotal"
        for item in result.discrepancies
    )



def test_unexpected_invoice_line_item():
    invoice = create_invoice()
    invoice.line_items.append(
        SimpleNamespace(
            description="Product C",
            quantity=Decimal("10"),
            unit_price=Decimal("5.00"),
            line_total=Decimal("50.00"),
        )
    )

    result = reconcile_invoice_with_purchase_order(
        invoice,
        create_purchase_order(),
    )

    assert result.status == "mismatched"
    assert any(
        item.field == "line_item"
        and item.invoice_value == "Product C"
        for item in result.discrepancies
    )
