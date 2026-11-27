from decimal import Decimal

from backend.app.schemas.invoice import InvoiceExtraction


def validate_invoice(invoice: InvoiceExtraction) -> list[str]:
    """
    Validate invoice calculations and return a list of discrepancies.

    An empty list means no calculation discrepancies were found.
    """

    errors: list[str] = []

    # 1. Validate individual line-item calculations.
    for index, item in enumerate(invoice.line_items, start=1):
        expected_total = item.quantity * item.unit_price

        if expected_total != item.line_total:
            errors.append(
                f"Line {index}: expected line total "
                f"{expected_total}, but found {item.line_total}."
            )

    # 2. Validate subtotal against the sum of line items.
    if invoice.subtotal is not None and invoice.line_items:
        calculated_subtotal = sum(
            (item.line_total for item in invoice.line_items),
            Decimal("0.00"),
        )

        if calculated_subtotal != invoice.subtotal:
            errors.append(
                f"Subtotal mismatch: calculated "
                f"{calculated_subtotal}, but found {invoice.subtotal}."
            )

    # 3. Validate grand total.
    if (
        invoice.subtotal is not None
        and invoice.tax_amount is not None
        and invoice.total_amount is not None
    ):
        calculated_total = invoice.subtotal + invoice.tax_amount

        if calculated_total != invoice.total_amount:
            errors.append(
                f"Grand total mismatch: calculated "
                f"{calculated_total}, but found {invoice.total_amount}."
            )

    return errors
