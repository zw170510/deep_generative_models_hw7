from typing import Literal

from pydantic import BaseModel, Field, field_validator


Category = Literal["deposit", "termination", "repair"]


class AskRequest(BaseModel):
    question: str = Field(
        min_length=1,
        max_length=2000,
        description="租屋押金、提前退租或修繕責任相關問題",
        examples=["房東不退押金，說牆壁有髒污，可以嗎？"],
    )

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("問題不可為空")
        return value


class ScopeResult(BaseModel):
    in_scope: bool
    category: Category | None


class Source(BaseModel):
    rank: int
    id: str
    law_name: str
    article: str
    chapter: str
    content: str
    source_url: str
    distance: float


class RAGResult(BaseModel):
    in_scope: bool
    category: Category | None
    answer: str
    sources: list[Source]
    model: str | None


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    ollama: bool
    vector_db: bool
    model: str
    document_count: int


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorDetail
