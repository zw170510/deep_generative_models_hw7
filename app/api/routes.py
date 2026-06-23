import chromadb
import httpx
from fastapi import APIRouter, Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import (
    CHROMA_COLLECTION,
    CHROMA_DB_PATH,
    OLLAMA_MODEL,
    OLLAMA_URL,
)
from app.models.schemas import (
    AskRequest,
    ErrorResponse,
    HealthResponse,
    RAGResult,
)
from app.services.ollama_client import OllamaUnavailableError
from app.services.rag_service import RAGService, get_default_service
from app.services.retriever import VectorStoreUnavailableError


router = APIRouter()


def get_rag_service() -> RAGService:
    return get_default_service()


def error_response(status_code: int, code: str, message: str) -> JSONResponse:
    return JSONResponse(
        status_code=status_code,
        content={"error": {"code": code, "message": message}},
    )


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        _request: Request, error: RequestValidationError
    ) -> JSONResponse:
        first_error = error.errors()[0] if error.errors() else {}
        message = first_error.get("msg", "請求資料格式錯誤")
        return error_response(422, "INVALID_REQUEST", str(message))

    @app.exception_handler(OllamaUnavailableError)
    async def ollama_exception_handler(
        _request: Request, error: OllamaUnavailableError
    ) -> JSONResponse:
        return error_response(503, "MODEL_UNAVAILABLE", str(error))

    @app.exception_handler(VectorStoreUnavailableError)
    async def vector_store_exception_handler(
        _request: Request, error: VectorStoreUnavailableError
    ) -> JSONResponse:
        return error_response(503, "VECTOR_DB_UNAVAILABLE", str(error))

    @app.exception_handler(OSError)
    async def embedding_exception_handler(
        _request: Request, error: OSError
    ) -> JSONResponse:
        return error_response(503, "EMBEDDING_MODEL_UNAVAILABLE", str(error))

    @app.exception_handler(Exception)
    async def unexpected_exception_handler(
        _request: Request, _error: Exception
    ) -> JSONResponse:
        return error_response(500, "INTERNAL_ERROR", "伺服器發生未預期錯誤")


@router.get("/health", response_model=HealthResponse, summary="檢查後端元件狀態")
def health() -> HealthResponse:
    ollama_ready = False
    try:
        response = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=2.0)
        response.raise_for_status()
        model_names = {model["name"] for model in response.json().get("models", [])}
        ollama_ready = OLLAMA_MODEL in model_names
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        pass

    vector_db_ready = False
    document_count = 0
    try:
        if CHROMA_DB_PATH.is_dir():
            client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))
            names = {collection.name for collection in client.list_collections()}
            if CHROMA_COLLECTION in names:
                collection = client.get_collection(CHROMA_COLLECTION)
                document_count = collection.count()
                vector_db_ready = document_count > 0
    except Exception:
        pass

    return HealthResponse(
        status="ok" if ollama_ready and vector_db_ready else "degraded",
        ollama=ollama_ready,
        vector_db=vector_db_ready,
        model=OLLAMA_MODEL,
        document_count=document_count,
    )


@router.post(
    "/ask",
    response_model=RAGResult,
    responses={
        422: {"model": ErrorResponse, "description": "請求資料格式錯誤"},
        503: {"model": ErrorResponse, "description": "模型或向量庫無法使用"},
        500: {"model": ErrorResponse, "description": "未預期錯誤"},
    },
    summary="查詢租屋法律資訊",
)
def ask(
    request: AskRequest,
    service: RAGService = Depends(get_rag_service),
) -> RAGResult:
    return service.ask(request.question)
