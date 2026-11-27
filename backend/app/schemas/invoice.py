
from datetime import date
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# ==========================================
# Invoice extraction schemas
# ==========================================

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
        pattern=r"^[A-Z]{3}$",
    )
    line_items: list[InvoiceLineItem] = Field(default_factory=list)
    subtotal: Optional[Decimal] = None
    tax_amount: Optional[Decimal] = None
    total_amount: Optional[Decimal] = None


# ==========================================
# API response schemas
# ==========================================

class InvoiceLineItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    line_number: int
    description: str
    quantity: Decimal
    unit_price: Decimal
    line_total: Decimal


class InvoiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    document_id: str
    invoice_number: str | None = None
    invoice_date: date | None = None
    due_date: date | None = None
    supplier_name: str | None = None
    supplier_tax_id: str | None = None
    purchase_order_number: str | None = None
    currency: str | None = None
    subtotal: Decimal | None = None
    tax_amount: Decimal | None = None
    total_amount: Decimal | None = None
    line_items: list[InvoiceLineItemResponse] = Field(
        default_factory=list
    )


class InvoiceProcessResponse(BaseModel):
    invoice: InvoiceResponse
    validation_errors: list[str] = Field(default_factory=list)
    processing_status: str
    message: str


class InvoiceListResponse(BaseModel):
    total: int
    invoices: list[InvoiceResponse]
