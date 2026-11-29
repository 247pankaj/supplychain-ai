from unittest.mock import MagicMock, patch

import pytest
from decimal import Decimal
from backend.app.services.gemini_invoice_extraction_service import (
    GeminiInvoiceExtractor,
)


@pytest.fixture
def extractor():
    with patch(
        "backend.app.services.gemini_invoice_extraction_service.genai.Client"
    ) as mock_client:
        service = GeminiInvoiceExtractor()
        service.client = mock_client.return_value
        yield service


def test_extract_invoice_successfully(extractor):
    mock_response = MagicMock()
    mock_response.text = """
    {
        "document_type": "invoice",
        "invoice_number": "INV-2026-001",
        "invoice_date": "2026-11-20",
        "due_date": "2026-12-20",
        "supplier_name": "Kaveri Distributors",
        "supplier_tax_id": "TAX123456",
        "purchase_order_number": "PO-2026-001",
        "currency": "EUR",
        "line_items": [
            {
                "description": "Industrial Bearings",
                "quantity": 10,
                "unit_price": 25.50,
                "line_total": 255.00
            }
        ],
        "subtotal": 255.00,
        "tax_amount": 53.55,
        "total_amount": 308.55
    }
    """

    extractor.client.models.generate_content.return_value = mock_response

    result = extractor.extract("Sample invoice text")

    assert result.invoice_number == "INV-2026-001"
    assert result.supplier_name == "Kaveri Distributors"
    assert result.currency == "EUR"
    assert result.total_amount == Decimal("308.55")
    assert len(result.line_items) == 1
    assert result.line_items[0].description == "Industrial Bearings"

    extractor.client.models.generate_content.assert_called_once()

def test_extract_rejects_empty_invoice_text(extractor):
    with pytest.raises(
        ValueError,
        match="Invoice text cannot be empty",
    ):
        extractor.extract("")

    extractor.client.models.generate_content.assert_not_called()

def test_extract_rejects_invalid_json(extractor):
    mock_response = MagicMock()
    mock_response.text = "This is not valid JSON"

    extractor.client.models.generate_content.return_value = mock_response

    with pytest.raises(
        ValueError,
        match="Gemini returned invalid invoice data",
    ):
        extractor.extract("Sample invoice text")

def test_extract_rejects_empty_gemini_response(extractor):
    mock_response = MagicMock()
    mock_response.text = None

    extractor.client.models.generate_content.return_value = mock_response

    with pytest.raises(
        RuntimeError,
        match="Gemini returned an empty response",
    ):
        extractor.extract("Sample invoice text")