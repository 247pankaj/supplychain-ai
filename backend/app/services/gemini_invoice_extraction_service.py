import json

from google import genai
from pydantic import ValidationError

from backend.app.core.config import settings
from backend.app.schemas.invoice import InvoiceExtraction
from backend.app.services.extraction_interface import (
    InvoiceExtractionInterface,
)


class GeminiInvoiceExtractor(InvoiceExtractionInterface):
    MODEL_NAME = "gemini-3.5-flash-lite"

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )


    def extract(self, invoice_text: str) -> InvoiceExtraction:
        if not invoice_text or not invoice_text.strip():
            raise ValueError("Invoice text cannot be empty.")

        prompt = f"""
You are an expert invoice data extraction system.

Extract invoice information from the text below.

Return ONLY a valid JSON object with these fields:

{{
    "document_type": "invoice",
    "invoice_number": null,
    "invoice_date": null,
    "due_date": null,
    "supplier_name": null,
    "supplier_tax_id": null,
    "purchase_order_number": null,
    "currency": null,
    "line_items": [],
    "subtotal": null,
    "tax_amount": null,
    "total_amount": null
}}

Rules:
1. Do not invent missing information. Use null.
2. Dates must use YYYY-MM-DD format.
3. Currency must use a three-letter uppercase ISO code.
4. Amounts and quantities must be numeric.
5. Extract every available line item.
6. Each line item must contain description, quantity,
   unit_price and line_total.
7. Return JSON only. Do not include Markdown or explanations.

Invoice text:
{invoice_text}
"""
        
        response = self.client.models.generate_content(
            model=self.MODEL_NAME,
            contents=prompt,
        )

        if not response.text:
            raise RuntimeError("Gemini returned an empty response.")

        try:
            extracted_data = json.loads(response.text)
            return InvoiceExtraction.model_validate(extracted_data)
        except (json.JSONDecodeError, ValidationError) as exc:
            raise ValueError(
                "Gemini returned invalid invoice data."
            ) from exc
