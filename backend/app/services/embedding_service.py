from google import genai

from backend.app.core.config import settings


class GeminiEmbeddingService:
    """Generate text embeddings using Google's Gemini API."""

    MODEL_NAME = "gemini-embedding-001"
    DIMENSION = 768

    def __init__(self):
        self.client = genai.Client(
            api_key=settings.gemini_api_key
        )

    def generate_embedding(self, text: str) -> list[float]:
        """Convert text into a numerical embedding vector."""
        if not text or not text.strip():
            raise ValueError("Text cannot be empty.")

        response = self.client.models.embed_content(
            model=self.MODEL_NAME,
            contents=text,
            config={
                "output_dimensionality": self.DIMENSION,
            },
        )

        if not response.embeddings:
            raise RuntimeError("Gemini returned no embedding.")

        return response.embeddings[0].values