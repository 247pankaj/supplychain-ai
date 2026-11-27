from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PurchaseOrderLineItem(BaseModel):
    line_number: int = Field(ge=1)
    description: str = Field(min_length=1, max_length=500)
    quantity: Decimal = Field(gt=0)
    unit_price: Decimal = Field(ge=0)
    line_total: Decimal = Field(ge=0)


class PurchaseOrderExtraction(BaseModel):
    po_number: str = Field(min_length=1, max_length=100)
    supplier_name: str = Field(min_length=1, max_length=255)
    order_date: date | None = None
    currency: str = Field(min_length=3, max_length=3)
    total_amount: Decimal = Field(ge=0)
    line_items: list[PurchaseOrderLineItem] = Field(min_length=1)


class PurchaseOrderLineItemResponse(PurchaseOrderLineItem):
    model_config = ConfigDict(from_attributes=True)

    id: str


class PurchaseOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    document_id: str
    po_number: str
    supplier_name: str
    order_date: date | None
    currency: str
    total_amount: Decimal
    line_items: list[PurchaseOrderLineItemResponse]


class PurchaseOrderProcessResponse(BaseModel):
    purchase_order: PurchaseOrderResponse
    message: str
