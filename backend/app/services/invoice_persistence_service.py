from sqlalchemy.orm import Session, selectinload

from backend.app.models.invoice import Invoice, InvoiceLineItem
from backend.app.schemas.invoice import InvoiceExtraction


def save_invoice(
    db: Session,
    document_id: str,
    invoice_data: InvoiceExtraction,
) -> Invoice:

    existing_invoice = (
        db.query(Invoice)
        .filter(Invoice.document_id == document_id)
        .first()
    )

    if existing_invoice:
        raise ValueError(
            f"An invoice already exists for document {document_id}"
        )

    invoice = Invoice(
        document_id=document_id,
        invoice_number=invoice_data.invoice_number,
        invoice_date=invoice_data.invoice_date,
        due_date=invoice_data.due_date,
        supplier_name=invoice_data.supplier_name,
        supplier_tax_id=invoice_data.supplier_tax_id,
        purchase_order_number=invoice_data.purchase_order_number,
        currency=invoice_data.currency,
        subtotal=invoice_data.subtotal,
        tax_amount=invoice_data.tax_amount,
        total_amount=invoice_data.total_amount,
    )

    for index, item in enumerate(invoice_data.line_items, start=1):
        invoice.line_items.append(
            InvoiceLineItem(
                line_number=index,
                description=item.description,
                quantity=item.quantity,
                unit_price=item.unit_price,
                line_total=item.line_total,
            )
        )

    try:
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        return invoice

    except Exception:
        db.rollback()
        raise


def get_invoice_by_id(
    db: Session,
    invoice_id: str,
) -> Invoice | None:
    """
    Retrieve one invoice using its invoice database ID,
    including its line items.
    """

    return (
        db.query(Invoice)
        .options(selectinload(Invoice.line_items))
        .filter(Invoice.id == invoice_id)
        .first()
    )


def get_invoice_by_document_id(
    db: Session,
    document_id: str,
) -> Invoice | None:
    """
    Retrieve an invoice using its associated document ID.
    """

    return (
        db.query(Invoice)
        .options(selectinload(Invoice.line_items))
        .filter(Invoice.document_id == document_id)
        .first()
    )


def get_all_invoices(
    db: Session,
    skip: int = 0,
    limit: int = 20,
) -> tuple[int, list[Invoice]]:
    """
    Retrieve invoices with pagination.

    Returns:
        Total number of invoices and the requested page.
    """

    total = db.query(Invoice).count()

    invoices = (
        db.query(Invoice)
        .options(selectinload(Invoice.line_items))
        .order_by(Invoice.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return total, invoices
