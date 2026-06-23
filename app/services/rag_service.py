from functools import lru_cache
from typing import Any

from app.core.config import TOP_K
from app.core.prompts import RETRIEVAL_HINTS, build_prompt
from app.models.schemas import RAGResult, Source
from app.services.ollama_client import OllamaClient
from app.services.retriever import Retriever
from app.services.scope import classify_scope


OUT_OF_SCOPE_MESSAGE = (
    "本系統目前僅支援租屋押金、提前退租與房屋修繕責任相關問題。"
)


class RAGService:
    def __init__(
        self,
        retriever: Retriever | None = None,
        ollama_client: OllamaClient | None = None,
        top_k: int = TOP_K,
    ) -> None:
        if top_k < 1:
            raise ValueError("top_k 必須大於 0")
        self.retriever = retriever or Retriever()
        self.ollama_client = ollama_client or OllamaClient()
        self.top_k = top_k

    def ask(self, question: str) -> RAGResult:
        question = question.strip()
        if not question:
            raise ValueError("問題不可為空")

        scope = classify_scope(question)
        if not scope.in_scope:
            return RAGResult(
                in_scope=False,
                category=None,
                answer=OUT_OF_SCOPE_MESSAGE,
                sources=[],
                model=None,
            )

        retrieval_question = f"{RETRIEVAL_HINTS[scope.category]} {question}"
        matches = self.retriever.retrieve(retrieval_question, self.top_k)
        answer = self.ollama_client.chat(build_prompt(question, matches))
        sources = [
            Source(
                rank=rank,
                id=match["id"],
                law_name=match["metadata"]["law_name"],
                article=match["metadata"]["article"],
                chapter=match["metadata"].get("chapter", ""),
                content=match["document"],
                source_url=match["metadata"]["source_url"],
                distance=match["distance"],
            )
            for rank, match in enumerate(matches, start=1)
        ]
        return RAGResult(
            in_scope=True,
            category=scope.category,
            answer=answer,
            sources=sources,
            model=self.ollama_client.model,
        )


@lru_cache(maxsize=1)
def get_default_service() -> RAGService:
    return RAGService()


def ask_rental_question(question: str) -> dict[str, Any]:
    return get_default_service().ask(question).model_dump()
