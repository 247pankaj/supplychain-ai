from sqlalchemy.orm import Session

from backend.app.models.purchase_order import (
    PurchaseOrder,
    PurchaseOrderLineItem,
)
from backend.app.schemas.purchase_order import PurchaseOrderExtraction
from backend.app.services.purchase_order_validation_service import (
    validate_purchase_order,
)


def save_purchase_order(
    db: Session,
    document_id: str,
    extracted_data: PurchaseOrderExtraction,
) -> PurchaseOrder:
    """
    Save a validated purchase order and its line items.

    All records are persisted in a single transaction.
    """

    # Validate business rules before writing to the database.
    validate_purchase_order(extracted_data)

    try:
        # Create the parent purchase order record.
        purchase_order = PurchaseOrder(
            document_id=document_id,
            po_number=extracted_data.po_number,
            supplier_name=extracted_data.supplier_name,
            order_date=extracted_data.order_date,
            currency=extracted_data.currency,
            total_amount=extracted_data.total_amount,
        )

        db.add(purchase_order)

        # Flush assigns the generated ID without committing.
        db.flush()

        # Create the associated line-item records.
        for item in extracted_data.line_items:
            line_item = PurchaseOrderLineItem(
                purchase_order_id=purchase_order.id,
                line_number=item.line_number,
                description=item.description,
                quantity=item.quantity,
                unit_price=item.unit_price,
                line_total=item.line_total,
            )

            db.add(line_item)

        # Commit parent and children together.
        db.commit()

        # Reload database-generated values and relationships.
        db.refresh(purchase_order)

        return purchase_order

    except Exception:
        db.rollback()
        raise
