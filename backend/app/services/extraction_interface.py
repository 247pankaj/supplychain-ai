from abc import ABC, abstractmethod

from backend.app.schemas.invoice import InvoiceExtraction


class InvoiceExtractionInterface(ABC):
    """
    Common interface for invoice extraction implementations.
    """

    @abstractmethod
    def extract(self, invoice_text: str) -> InvoiceExtraction:
        """
        Extract structured invoice information from text.
        """
        pass
