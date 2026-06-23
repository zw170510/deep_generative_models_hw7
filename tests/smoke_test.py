import argparse
from dataclasses import dataclass

import httpx


DEFAULT_API_URL = "http://127.0.0.1:8000"


@dataclass(frozen=True)
class TestCase:
    name: str
    question: str
    expected_in_scope: bool


TEST_CASES = [
    TestCase(
        name="押金返還",
        question="租約結束後房東不退押金，我可以怎麼處理？",
        expected_in_scope=True,
    ),
    TestCase(
        name="押金扣款",
        question="房東可以把全部押金扣作清潔費嗎？",
        expected_in_scope=True,
    ),
    TestCase(
        name="提前退租",
        question="工作調動需要提前退租，房東可以收違約金嗎？",
        expected_in_scope=True,
    ),
    TestCase(
        name="終止租約",
        question="租期還沒到，我想解約搬走需要注意什麼？",
        expected_in_scope=True,
    ),
    TestCase(
        name="漏水修繕",
        question="租屋處一直漏水，房東不修繕怎麼辦？",
        expected_in_scope=True,
    ),
    TestCase(
        name="設備故障",
        question="租屋附的冷氣壞掉，維修費應該由誰負擔？",
        expected_in_scope=True,
    ),
    TestCase(
        name="損壞扣押金",
        question="退租時牆壁有損壞，房東能直接扣押金嗎？",
        expected_in_scope=True,
    ),
    TestCase(
        name="勞資問題",
        question="公司沒有支付我的加班費，應該怎麼辦？",
        expected_in_scope=False,
    ),
    TestCase(
        name="婚姻問題",
        question="夫妻想要離婚，需要準備哪些文件？",
        expected_in_scope=False,
    ),
    TestCase(
        name="交通問題",
        question="收到交通罰單後不同意處罰，該如何處理？",
        expected_in_scope=False,
    ),
]


def validate_response(case: TestCase, data: object) -> list[str]:
    errors = []
    if not isinstance(data, dict):
        return ["回應不是 JSON object"]

    answer = data.get("answer")
    if not isinstance(answer, str) or not answer.strip():
        errors.append("answer 不是非空字串")

    actual_in_scope = data.get("in_scope")
    if actual_in_scope is not case.expected_in_scope:
        errors.append(
            f"in_scope 預期 {case.expected_in_scope}，實際 {actual_in_scope}"
        )

    sources = data.get("sources")
    if case.expected_in_scope:
        if not isinstance(sources, list) or not sources:
            errors.append("範圍內問題沒有引用來源")
    elif sources != []:
        errors.append("範圍外問題未被拒絕，仍回傳引用來源")

    return errors


def run_test_case(
    client: httpx.Client,
    api_url: str,
    case: TestCase,
) -> tuple[bool, str]:
    try:
        response = client.post(
            f"{api_url}/ask",
            json={"question": case.question},
        )
    except httpx.HTTPError as error:
        return False, f"API 連線失敗：{error}"

    if response.status_code != 200:
        return False, f"API 回傳 HTTP {response.status_code}：{response.text[:200]}"

    try:
        data = response.json()
    except ValueError:
        return False, "API 回傳內容不是合法 JSON"

    errors = validate_response(case, data)
    if errors:
        return False, "；".join(errors)

    source_count = len(data["sources"])
    return True, f"in_scope={data['in_scope']}, sources={source_count}"


def check_health(client: httpx.Client, api_url: str) -> dict[str, object]:
    try:
        response = client.get(f"{api_url}/health")
        response.raise_for_status()
        data = response.json()
    except (httpx.HTTPError, ValueError) as error:
        raise RuntimeError(f"無法通過 API 健康檢查：{error}") from error

    if data.get("status") != "ok":
        raise RuntimeError(f"API 尚未就緒：{data}")
    return data


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="執行租屋 RAG API 的 10 題 smoke test。")
    parser.add_argument(
        "--api-url",
        default=DEFAULT_API_URL,
        help=f"FastAPI 位址（預設：{DEFAULT_API_URL}）",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=180.0,
        help="每題逾時秒數（預設：180）",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    api_url = args.api_url.rstrip("/")
    passed = 0

    with httpx.Client(timeout=args.timeout) as client:
        try:
            health = check_health(client, api_url)
        except RuntimeError as error:
            raise SystemExit(f"測試無法開始：{error}") from error

        print(
            "API 健康檢查通過："
            f"model={health['model']}, documents={health['document_count']}\n",
            flush=True,
        )

        for index, case in enumerate(TEST_CASES, start=1):
            success, detail = run_test_case(client, api_url, case)
            status = "PASS" if success else "FAIL"
            scope_label = "範圍內" if case.expected_in_scope else "範圍外"
            print(
                f"[{index:02d}/10] {status} {case.name}（{scope_label}）：{detail}",
                flush=True,
            )
            if success:
                passed += 1

    failed = len(TEST_CASES) - passed
    print(
        f"\n測試總結：{passed}/{len(TEST_CASES)} 通過，{failed} 題失敗",
        flush=True,
    )
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
