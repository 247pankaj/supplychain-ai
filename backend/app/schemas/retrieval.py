from pydantic import BaseModel, Field


class RetrievalRequest(BaseModel):
    query: str = Field(
        min_length=1,
        description="Question to search for",
    )
    limit: int = Field(default=5, ge=1, le=20)


class RetrievedChunk(BaseModel):
    document_id: str
    chunk_index: int
    content: str


class RetrievalResponse(BaseModel):
    query: str
    results: list[RetrievedChunk]