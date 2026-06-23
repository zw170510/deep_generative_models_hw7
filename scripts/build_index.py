import argparse
from pathlib import Path
from typing import Any

from app.core.config import (
    CHROMA_COLLECTION,
    CHROMA_DB_PATH,
    EMBEDDING_DEVICE,
    RAG_DATA_PATH,
)
from app.services.retriever import build_index, query_index


def print_matches(question: str, matches: list[dict[str, Any]]) -> None:
    print(f"\n查詢：{question}")
    for rank, match in enumerate(matches, start=1):
        metadata = match["metadata"]
        print(f"\n[{rank}] {metadata['law_name']} {metadata['article']}")
        print(f"距離：{match['distance']}")
        if metadata.get("chapter"):
            print(f"章節：{metadata['chapter']}")
        print(match["document"])
        print(f"來源：{metadata['source_url']}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="建立及查詢租屋法規向量索引。")
    parser.add_argument("--db-path", type=Path, default=CHROMA_DB_PATH)
    parser.add_argument("--collection", default=CHROMA_COLLECTION)
    parser.add_argument("--device", default=EMBEDDING_DEVICE)
    subparsers = parser.add_subparsers(dest="command", required=True)

    build_parser = subparsers.add_parser("build", help="建立 ChromaDB 索引")
    build_parser.add_argument("--data", type=Path, default=RAG_DATA_PATH)
    build_parser.add_argument("--batch-size", type=int, default=16)

    query_parser = subparsers.add_parser("query", help="執行 Top-K 語意查詢")
    query_parser.add_argument("question", help="查詢文字")
    query_parser.add_argument("--top-k", type=int, default=3)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        if args.command == "build":
            if args.batch_size < 1:
                raise ValueError("batch-size 必須大於 0")
            build_index(
                data_path=args.data,
                db_path=args.db_path,
                collection_name=args.collection,
                device=args.device,
                batch_size=args.batch_size,
            )
        else:
            matches = query_index(
                question=args.question,
                db_path=args.db_path,
                collection_name=args.collection,
                device=args.device,
                top_k=args.top_k,
            )
            print_matches(args.question, matches)
    except (FileNotFoundError, ValueError, OSError) as error:
        raise SystemExit(f"執行失敗：{error}") from error


if __name__ == "__main__":
    main()
