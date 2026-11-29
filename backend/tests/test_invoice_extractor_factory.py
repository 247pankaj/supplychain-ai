import pytest

from backend.app.services.gemini_invoice_extraction_service import GeminiInvoiceExtractor
from backend.app.services.invoice_extractor_factory import (
    get_invoice_extractor,
)
from backend.app.services.invoice_extraction_service import (
    RegexInvoiceExtractor,
)


def test_factory_returns_regex_extractor(monkeypatch):
    monkeypatch.setattr(
        "backend.app.services.invoice_extractor_factory.settings.invoice_extraction_provider",
        "regex",
    )

    extractor = get_invoice_extractor()

    assert isinstance(extractor, RegexInvoiceExtractor)

def test_factory_returns_gemini_extractor(monkeypatch):
    monkeypatch.setattr(
        "backend.app.services.invoice_extractor_factory.settings.invoice_extraction_provider",
        "gemini",
    )

    extractor = get_invoice_extractor()

    assert isinstance(extractor, GeminiInvoiceExtractor)


def test_factory_rejects_unsupported_provider(monkeypatch):
    monkeypatch.setattr(
        "backend.app.services.invoice_extractor_factory.settings.invoice_extraction_provider",
        "unsupported",
    )

    with pytest.raises(ValueError, match="Unsupported invoice extraction provider"):
        get_invoice_extractor()


def test_factory_rejects_unimplemented_local_llm(monkeypatch):
    monkeypatch.setattr(
        "backend.app.services.invoice_extractor_factory.settings.invoice_extraction_provider",
        "local_llm",
    )

    with pytest.raises(NotImplementedError, match="has not been implemented"):
        get_invoice_extractor()
