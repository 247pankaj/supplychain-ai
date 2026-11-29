from backend.app.core.config import settings
from backend.app.services.extraction_interface import (
    InvoiceExtractionInterface,
)
from backend.app.services.invoice_extraction_service import (
    RegexInvoiceExtractor,
)
from backend.app.services.gemini_invoice_extraction_service import (
    GeminiInvoiceExtractor,
)


def get_invoice_extractor() -> InvoiceExtractionInterface:
    """
    Return the configured invoice extraction implementation.
    """
    provider = settings.invoice_extraction_provider.lower()

    if provider == "regex":
        return RegexInvoiceExtractor()

    if provider == "gemini":
        return GeminiInvoiceExtractor()

    if provider == "local_llm":
        raise NotImplementedError(
            "Local LLM invoice extraction has not been implemented yet."
        )

    raise ValueError(
        f"Unsupported invoice extraction provider: {provider}"
    )
