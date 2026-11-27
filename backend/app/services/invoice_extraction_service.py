import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

from backend.app.schemas.invoice import (
    InvoiceExtraction,
    InvoiceLineItem,
)


def extract_invoice_fields(invoice_text: str) -> InvoiceExtraction:
    """
    Extract structured invoice information from plain text.

    Args:
        invoice_text: Text extracted from an invoice PDF.

    Returns:
        Validated InvoiceExtraction object.
    """

    if not invoice_text or not invoice_text.strip():
        raise ValueError("Invoice text cannot be empty.")

    # Helper: extract a value following a label.
    def extract_value(pattern: str) -> str | None:
        match = re.search(pattern, invoice_text, re.IGNORECASE | re.MULTILINE)
        return match.group(1).strip() if match else None

    # Helper: convert monetary values safely.
    def to_decimal(value: str | None) -> Decimal | None:
        if value is None:
            return None

        try:
            return Decimal(value.replace(",", "").strip())
        except InvalidOperation:
            return None

    # Extract basic invoice fields.
    invoice_number = extract_value(
        r"Invoice Number:\s*(.+)"
    )

    invoice_date_text = extract_value(
        r"Invoice Date:\s*(.+)"
    )

    due_date_text = extract_value(
        r"Due Date:\s*(.+)"
    )

    supplier_name = extract_value(
        r"Supplier:\s*(.+)"
    )

    purchase_order_number = extract_value(
        r"Purchase Order:\s*(.+)"
    )

    currency = extract_value(
        r"Currency:\s*([A-Z]{3})"
    )

    # Parse dates.
    invoice_date = None
    if invoice_date_text:
        invoice_date = datetime.strptime(
            invoice_date_text, "%d %B %Y"
        ).date()

    due_date = None
    if due_date_text:
        due_date = datetime.strptime(
            due_date_text, "%d %B %Y"
        ).date()

    # Extract invoice line items.
    line_items = []

    line_pattern = re.compile(
        r"^(.+?)\s+(\d+(?:\.\d+)?)\s+"
        r"(\d+(?:\.\d{1,2})?)\s+"
        r"(\d+(?:\.\d{1,2})?)\s*$",
        re.MULTILINE,
    )

    for match in line_pattern.finditer(invoice_text):
        description = match.group(1).strip()

        # Ignore lines that are not actual products.
        if description.lower() in {
            "invoice number",
            "invoice date",
            "due date",
            "supplier",
            "purchase order",
            "currency",
        }:
            continue

        line_items.append(
            InvoiceLineItem(
                description=description,
                quantity=Decimal(match.group(2)),
                unit_price=Decimal(match.group(3)),
                line_total=Decimal(match.group(4)),
            )
        )

    # Extract totals.
    subtotal = to_decimal(
        extract_value(r"Subtotal:\s*([\d,]+(?:\.\d{1,2})?)")
    )

    tax_amount = to_decimal(
        extract_value(r"Tax:\s*([\d,]+(?:\.\d{1,2})?)")
    )

    total_amount = to_decimal(
        extract_value(r"Grand Total:\s*([\d,]+(?:\.\d{1,2})?)")
    )

    # Build and validate the structured result.
    return InvoiceExtraction(
        document_type="invoice",
        invoice_number=invoice_number,
        invoice_date=invoice_date,
        due_date=due_date,
        supplier_name=supplier_name,
        purchase_order_number=purchase_order_number,
        currency=currency,
        line_items=line_items,
        subtotal=subtotal,
        tax_amount=tax_amount,
        total_amount=total_amount,
    )
