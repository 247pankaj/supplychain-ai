import re

from backend.app.models.invoice import Invoice
from backend.app.models.purchase_order import PurchaseOrder
from backend.app.schemas.reconciliation import (
    ReconciliationDiscrepancy,
    ReconciliationResult,
)


def normalize_text(value: str | None) -> str:
    """Normalize text for case-insensitive comparisons."""
    if value is None:
        return ""
    return re.sub(r"\s+", " ", value.strip()).casefold()


def reconcile_invoice_with_purchase_order(
    invoice: Invoice,
    purchase_order: PurchaseOrder,
) -> ReconciliationResult:
    discrepancies: list[ReconciliationDiscrepancy] = []

    def add_discrepancy(
        field: str,
        description: str,
        invoice_value: str | None = None,
        purchase_order_value: str | None = None,
    ) -> None:
        discrepancies.append(
            ReconciliationDiscrepancy(
                field=field,
                description=description,
                invoice_value=invoice_value,
                purchase_order_value=purchase_order_value,
            )
        )

    # 1. Compare supplier names.
    if normalize_text(invoice.supplier_name) != normalize_text(
        purchase_order.supplier_name
    ):
        add_discrepancy(
            "supplier_name",
            "Supplier name does not match.",
            invoice.supplier_name,
            purchase_order.supplier_name,
        )

    # 2. Compare PO numbers.
    if normalize_text(invoice.purchase_order_number) != normalize_text(
        purchase_order.po_number
    ):
        add_discrepancy(
            "purchase_order_number",
            "Purchase Order number does not match.",
            invoice.purchase_order_number,
            purchase_order.po_number,
        )

    # 3. Compare currencies.
    invoice_currency = (invoice.currency or "").strip().upper()
    po_currency = (purchase_order.currency or "").strip().upper()

    if invoice_currency != po_currency:
        add_discrepancy(
            "currency",
            "Currency does not match.",
            invoice_currency or None,
            po_currency or None,
        )

    # 4. Compare invoice subtotal (excluding tax) with PO total.
    if invoice.subtotal != purchase_order.total_amount:
        add_discrepancy(
            "subtotal",
            "Invoice subtotal does not match Purchase Order total.",
            str(invoice.subtotal),
            str(purchase_order.total_amount),
        )

    # 5. Match line items by normalized description.
    unmatched_po_items = list(purchase_order.line_items)

    for invoice_item in invoice.line_items:
        normalized_description = normalize_text(invoice_item.description)

        matching_index = next(
            (
                index
                for index, po_item in enumerate(unmatched_po_items)
                if normalize_text(po_item.description) == normalized_description
            ),
            None,
        )

        if matching_index is None:
            add_discrepancy(
                "line_item",
                "Invoice line item has no matching Purchase Order line.",
                invoice_item.description,
                None,
            )
            continue

        po_item = unmatched_po_items.pop(matching_index)

        # 6. Compare quantity.
        if invoice_item.quantity != po_item.quantity:
            add_discrepancy(
                "quantity",
                f"Quantity mismatch for {invoice_item.description}.",
                str(invoice_item.quantity),
                str(po_item.quantity),
            )

        # 7. Compare unit price.
        if invoice_item.unit_price != po_item.unit_price:
            add_discrepancy(
                "unit_price",
                f"Unit price mismatch for {invoice_item.description}.",
                str(invoice_item.unit_price),
                str(po_item.unit_price),
            )

        # 8. Compare line total.
        if invoice_item.line_total != po_item.line_total:
            add_discrepancy(
                "line_total",
                f"Line total mismatch for {invoice_item.description}.",
                str(invoice_item.line_total),
                str(po_item.line_total),
            )

    # 9. Find PO items missing from the invoice.
    for po_item in unmatched_po_items:
        add_discrepancy(
            "line_item",
            "Purchase Order line item is missing from the invoice.",
            None,
            po_item.description,
        )

    status = "mismatched" if discrepancies else "matched"

    return ReconciliationResult(
        invoice_id=invoice.id,
        purchase_order_id=purchase_order.id,
        status=status,
        discrepancies=discrepancies,
    )
