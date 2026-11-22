from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class InvoiceLineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")

    description: str
    quantity: Decimal = Field(ge=0)
    unit_price: Decimal = Field(ge=0)
    line_total: Decimal = Field(ge=0)


class InvoiceExtraction(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_type: str = "invoice"

    invoice_number: Optional[str] = None
    invoice_date: Optional[date] = None
    due_date: Optional[date] = None

    supplier_name: Optional[str] = None
    supplier_tax_id: Optional[str] = None

    purchase_order_number: Optional[str] = None

    currency: Optional[str] = Field(
        default=None,
        pattern=r"^[A-Z]{3}$"
    )

    line_items: list[InvoiceLineItem] = Field(
        default_factory=list
    )

    subtotal: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    total_amount: Optional[Decimal] = None
