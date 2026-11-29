from pydantic import BaseModel, Field, field_validator


class RAGRequest(BaseModel):
    question: str = Field(
        min_length=1,
        description="Question about uploaded supplier documents",
    )
    limit: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Maximum number of document chunks to retrieve",
    )
    document_id: str | None = Field(
        default=None,
        description="Optional document ID to restrict retrieval to a specific document",
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Question cannot be empty or whitespace.")
        return value


class RAGSource(BaseModel):
    document_id: str
    chunk_index: int
    content: str


class RAGResponse(BaseModel):
    question: str
    answer: str
    sources: list[RAGSource]
