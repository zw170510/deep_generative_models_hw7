import argparse
import json
from pathlib import Path

import xmltodict


def convert_xml_to_json(input_path: Path, output_path: Path, indent: int) -> None:
    if not input_path.is_file():
        raise FileNotFoundError(f"找不到 XML 檔案：{input_path}")
    if input_path.resolve() == output_path.resolve():
        raise ValueError("輸入與輸出路徑不可相同")

    with input_path.open("rb") as xml_file:
        data = xmltodict.parse(xml_file, disable_entities=True)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as json_file:
        json.dump(data, json_file, ensure_ascii=False, indent=indent)
        json_file.write("\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="將 XML 檔案轉換成保留繁體中文的 JSON 檔案。"
    )
    parser.add_argument("input", type=Path, help="輸入 XML 檔案路徑")
    parser.add_argument("output", type=Path, nargs="?", help="輸出 JSON 路徑")
    parser.add_argument("--indent", type=int, default=2)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    output_path = args.output or args.input.with_suffix(".json")
    try:
        convert_xml_to_json(args.input, output_path, args.indent)
    except (FileNotFoundError, ValueError, OSError) as error:
        raise SystemExit(f"轉換失敗：{error}") from error
    print(f"轉換完成：{args.input} -> {output_path}")


if __name__ == "__main__":
    main()
