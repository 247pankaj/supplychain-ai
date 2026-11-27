from decimal import Decimal

from backend.app.schemas.purchase_order import PurchaseOrderExtraction


class PurchaseOrderValidationError(Exception):
    """Raised when purchase order business validation fails."""


def validate_purchase_order(
    purchase_order: PurchaseOrderExtraction,
) -> None:
    line_numbers = [
        item.line_number for item in purchase_order.line_items
    ]

    if len(line_numbers) != len(set(line_numbers)):
        raise PurchaseOrderValidationError(
            "Duplicate purchase order line numbers found."
        )

    calculated_total = Decimal("0.00")

    for item in purchase_order.line_items:
        expected_line_total = (
            item.quantity * item.unit_price
        ).quantize(Decimal("0.01"))

        if item.line_total != expected_line_total:
            raise PurchaseOrderValidationError(
                f"Line {item.line_number}: "
                f"expected {expected_line_total}, "
                f"got {item.line_total}."
            )

        calculated_total += item.line_total

    calculated_total = calculated_total.quantize(
        Decimal("0.01")
    )

    if calculated_total != purchase_order.total_amount:
        raise PurchaseOrderValidationError(
            f"Purchase order total mismatch: "
            f"expected {calculated_total}, "
            f"got {purchase_order.total_amount}."
        )
