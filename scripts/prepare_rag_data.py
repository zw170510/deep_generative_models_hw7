import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from app.core.config import PROJECT_ROOT, RAG_DATA_PATH


TARGET_LAWS = {"民法", "租賃住宅市場發展及管理條例", "消費者保護法"}
CHAPTER_LEVELS = {"編": 0, "章": 1, "節": 2, "款": 3, "目": 4}
CHAPTER_PATTERN = re.compile(r"^第\s*\S+\s*([編章節款目])")
DELETED_CONTENT = {"刪除", "（刪除）", "(刪除)"}


def clean_text(value: str | None) -> str:
    if not value:
        return ""
    lines = (line.strip() for line in value.replace("\r\n", "\n").split("\n"))
    return "\n".join(line for line in lines if line)


def compact_text(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def update_chapter_path(chapters: list[str], heading: str) -> None:
    match = CHAPTER_PATTERN.match(heading)
    if not match:
        return
    level = CHAPTER_LEVELS[match.group(1)]
    del chapters[level:]
    while len(chapters) < level:
        chapters.append("")
    chapters.append(heading)


def make_document(law_name: str, article: str, content: str, chapter: str) -> str:
    fields = [f"法規名稱：{law_name}"]
    if chapter:
        fields.append(f"章節：{chapter}")
    fields.extend((f"條號：{article}", f"條文內容：{content}"))
    return "\n".join(fields)


def extract_documents(xml_path: Path) -> tuple[list[dict[str, object]], set[str]]:
    documents: list[dict[str, object]] = []
    found_laws: set[str] = set()
    for _, element in ET.iterparse(xml_path, events=("end",)):
        if element.tag != "法規":
            continue
        law_name = compact_text(element.findtext("法規名稱"))
        if law_name not in TARGET_LAWS:
            element.clear()
            continue

        found_laws.add(law_name)
        source_url = compact_text(element.findtext("法規網址"))
        amended_date = compact_text(element.findtext("最新異動日期"))
        law_category = compact_text(element.findtext("法規類別"))
        law_content = element.find("法規內容")
        chapters: list[str] = []
        if law_content is None:
            element.clear()
            continue

        for child in law_content:
            if child.tag == "編章節":
                update_chapter_path(chapters, compact_text(child.text))
                continue
            if child.tag != "條文":
                continue
            article = compact_text(child.findtext("條號"))
            content = clean_text(child.findtext("條文內容"))
            if not article or not content or content in DELETED_CONTENT:
                continue

            chapter = " > ".join(item for item in chapters if item)
            documents.append(
                {
                    "id": f"{law_name}-{article}".replace(" ", ""),
                    "document": make_document(law_name, article, content, chapter),
                    "metadata": {
                        "law_name": law_name,
                        "article": article,
                        "chapter": chapter,
                        "source_url": source_url,
                        "amended_date": amended_date,
                        "law_category": law_category,
                    },
                }
            )
        element.clear()
    return documents, found_laws


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="從全國法規 XML 擷取指定法規，轉成 RAG 資料。"
    )
    parser.add_argument(
        "input", type=Path, nargs="?", default=PROJECT_ROOT / "data" / "law.xml"
    )
    parser.add_argument("output", type=Path, nargs="?", default=RAG_DATA_PATH)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if not args.input.is_file():
        raise SystemExit(f"找不到來源 XML：{args.input}")
    try:
        documents, found_laws = extract_documents(args.input)
    except (ET.ParseError, OSError) as error:
        raise SystemExit(f"處理失敗：{error}") from error

    missing_laws = TARGET_LAWS - found_laws
    if missing_laws:
        raise SystemExit(f"來源資料缺少目標法規：{'、'.join(sorted(missing_laws))}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as output_file:
        json.dump(documents, output_file, ensure_ascii=False, indent=2)
        output_file.write("\n")

    print(f"輸出完成：{args.output}")
    print(f"文件總數：{len(documents)}")
    for law_name in sorted(TARGET_LAWS):
        count = sum(
            document["metadata"]["law_name"] == law_name for document in documents
        )
        print(f"- {law_name}：{count} 條")


if __name__ == "__main__":
    main()
