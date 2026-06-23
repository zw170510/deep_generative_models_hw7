import json
from pathlib import Path
from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer

from app.core.config import (
    CHROMA_COLLECTION,
    CHROMA_DB_PATH,
    EMBEDDING_DEVICE,
    EMBEDDING_MODEL,
    RAG_DATA_PATH,
    TOP_K,
)


class VectorStoreUnavailableError(RuntimeError):
    """Unable to query the vector store."""


def load_embedding_model(
    device: str = EMBEDDING_DEVICE,
    allow_download: bool = False,
) -> SentenceTransformer:
    print(f"載入 Embedding 模型：{EMBEDDING_MODEL}（device={device}）")
    try:
        return SentenceTransformer(
            EMBEDDING_MODEL,
            device=device,
            local_files_only=True,
        )
    except OSError:
        if not allow_download:
            raise OSError(
                f"本機找不到 {EMBEDDING_MODEL}，請先執行 build 下載模型"
            ) from None
        print("本機尚無模型快取，開始從 Hugging Face 下載...")
        return SentenceTransformer(EMBEDDING_MODEL, device=device)


def load_documents(data_path: Path = RAG_DATA_PATH) -> list[dict[str, Any]]:
    if not data_path.is_file():
        raise FileNotFoundError(f"找不到 RAG 資料：{data_path}")

    with data_path.open(encoding="utf-8") as data_file:
        documents = json.load(data_file)

    if not isinstance(documents, list) or not documents:
        raise ValueError("RAG 資料必須是非空的 JSON 陣列")

    required_keys = {"id", "document", "metadata"}
    for index, document in enumerate(documents):
        if not isinstance(document, dict) or not required_keys <= document.keys():
            raise ValueError(f"第 {index + 1} 筆資料缺少 id、document 或 metadata")

    ids = [document["id"] for document in documents]
    if len(ids) != len(set(ids)):
        raise ValueError("RAG 資料包含重複 ID")
    return documents


def get_client(db_path: Path = CHROMA_DB_PATH) -> chromadb.PersistentClient:
    db_path.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(db_path))


def build_index(
    data_path: Path = RAG_DATA_PATH,
    db_path: Path = CHROMA_DB_PATH,
    collection_name: str = CHROMA_COLLECTION,
    device: str = EMBEDDING_DEVICE,
    batch_size: int = 16,
) -> int:
    documents = load_documents(data_path)
    model = load_embedding_model(device, allow_download=True)
    texts = [document["document"] for document in documents]
    print(f"將 {len(texts)} 筆法規轉換為向量...")
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    client = get_client(db_path)
    existing_names = {collection.name for collection in client.list_collections()}
    if collection_name in existing_names:
        client.delete_collection(collection_name)
    collection = client.create_collection(
        name=collection_name,
        metadata={
            "description": "台灣租屋相關法規",
            "embedding_model": EMBEDDING_MODEL,
            "hnsw:space": "cosine",
        },
    )

    for start in range(0, len(documents), 100):
        end = start + 100
        batch = documents[start:end]
        collection.add(
            ids=[document["id"] for document in batch],
            documents=[document["document"] for document in batch],
            metadatas=[document["metadata"] for document in batch],
            embeddings=embeddings[start:end].tolist(),
        )

    print(f"索引建立完成：{db_path} / {collection_name}")
    print(f"索引文件數：{collection.count()}")
    return collection.count()


def query_index(
    question: str,
    db_path: Path = CHROMA_DB_PATH,
    collection_name: str = CHROMA_COLLECTION,
    device: str = EMBEDDING_DEVICE,
    top_k: int = TOP_K,
    model: SentenceTransformer | None = None,
) -> list[dict[str, Any]]:
    if not question.strip():
        raise ValueError("查詢文字不可為空")
    if top_k < 1:
        raise ValueError("top_k 必須大於 0")

    client = get_client(db_path)
    existing_names = {collection.name for collection in client.list_collections()}
    if collection_name not in existing_names:
        raise ValueError(f"找不到索引集合：{collection_name}，請先執行 build")

    collection = client.get_collection(collection_name)
    model = model or load_embedding_model(device)
    query_embedding = model.encode(
        [question], normalize_embeddings=True, show_progress_bar=False
    )[0]
    result = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    return [
        {
            "id": document_id,
            "document": document,
            "metadata": metadata,
            "distance": round(float(distance), 6),
        }
        for document_id, document, metadata, distance in zip(
            result["ids"][0],
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
            strict=True,
        )
    ]


def is_rental_source(match: dict[str, Any]) -> bool:
    metadata = match["metadata"]
    law_name = metadata["law_name"]
    chapter = "".join(metadata.get("chapter", "").split())
    if law_name == "民法":
        return "第五節租賃" in chapter
    if law_name == "租賃住宅市場發展及管理條例":
        return "第二章健全住宅租賃關係" in chapter
    if law_name == "消費者保護法":
        return "定型化契約" in chapter or "消費爭議" in chapter
    return False


def select_sources(
    matches: list[dict[str, Any]], top_k: int
) -> list[dict[str, Any]]:
    preferred = [match for match in matches if is_rental_source(match)]
    fallback = [match for match in matches if not is_rental_source(match)]
    return (preferred + fallback)[:top_k]


class Retriever:
    def __init__(
        self,
        db_path: Path = CHROMA_DB_PATH,
        collection_name: str = CHROMA_COLLECTION,
        device: str = EMBEDDING_DEVICE,
        model: SentenceTransformer | None = None,
    ) -> None:
        self.db_path = db_path
        self.collection_name = collection_name
        self.device = device
        self.model = model or load_embedding_model(device)

    def retrieve(self, question: str, top_k: int = TOP_K) -> list[dict[str, Any]]:
        try:
            candidates = query_index(
                question=question,
                db_path=self.db_path,
                collection_name=self.collection_name,
                device=self.device,
                top_k=top_k * 4,
                model=self.model,
            )
        except (ValueError, OSError) as error:
            raise VectorStoreUnavailableError(str(error)) from error
        return select_sources(candidates, top_k)
