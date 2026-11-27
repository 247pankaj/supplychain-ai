from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.app.core.database import Base
from backend.app.models.document import Document
from backend.app.models.purchase_order import PurchaseOrder
from backend.app.schemas.purchase_order import PurchaseOrderExtraction
from backend.app.services.purchase_order_persistence_service import (
    save_purchase_order,
)


TEST_DATABASE_URL = (
    "postgresql+psycopg://supplychain_user:"
    "local_dev_password@localhost:5432/supplychain_api_test"
)

engine = create_engine(TEST_DATABASE_URL)

TestingSessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    try:
        yield db
    finally:
        db.close()


def create_test_document(db):
    document = Document(
        id=str(uuid4()),
        original_filename="test_purchase_order.xlsx",
        file_hash=uuid4().hex + uuid4().hex,
        storage_path="uploads/test_purchase_order.xlsx",
        mime_type=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        file_size=1024,
        processing_status="extracted",
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def create_valid_purchase_order():
    return PurchaseOrderExtraction(
        po_number="PO-2026-101",
        supplier_name="Kaveri Distributors",
        order_date=date(2026, 1, 10),
        currency="EUR",
        total_amount=Decimal("2200.00"),
        line_items=[
            {
                "line_number": 1,
                "description": "Product A",
                "quantity": Decimal("100"),
                "unit_price": Decimal("12"),
                "line_total": Decimal("1200"),
            },
            {
                "line_number": 2,
                "description": "Product B",
                "quantity": Decimal("50"),
                "unit_price": Decimal("20"),
                "line_total": Decimal("1000"),
            },
        ],
    )


def test_save_purchase_order_with_line_items(db_session):
    document = create_test_document(db_session)
    extracted_data = create_valid_purchase_order()

    purchase_order = save_purchase_order(
        db=db_session,
        document_id=document.id,
        extracted_data=extracted_data,
    )

    assert purchase_order.id is not None
    assert purchase_order.document_id == document.id
    assert purchase_order.po_number == "PO-2026-101"
    assert purchase_order.supplier_name == "Kaveri Distributors"
    assert purchase_order.total_amount == Decimal("2200.00")

    assert len(purchase_order.line_items) == 2

    assert purchase_order.line_items[0].description == "Product A"
    assert purchase_order.line_items[1].description == "Product B"


def test_invalid_purchase_order_is_not_saved(db_session):
    document = create_test_document(db_session)
    extracted_data = create_valid_purchase_order()

    extracted_data.line_items[0].line_total = Decimal("1100")

    with pytest.raises(Exception):
        save_purchase_order(
            db=db_session,
            document_id=document.id,
            extracted_data=extracted_data,
        )

    saved_order = db_session.query(PurchaseOrder).filter_by(
        document_id=document.id
    ).first()

    assert saved_order is None
