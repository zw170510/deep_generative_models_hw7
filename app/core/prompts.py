from typing import Any

from app.models.schemas import Category


SYSTEM_PROMPT = """你是台灣租屋法律資訊助理。
你只能根據使用者訊息中提供的參考法規回答，不得引用外部知識或虛構法條。
如果參考法規不足以判斷，必須清楚說明資料不足，不可自行推測。
使用繁體中文，語氣清楚中立，不得宣稱提供正式法律意見。
每項法律說明都要使用 [1]、[2]、[3] 格式標示依據來源。
建議處理方式不得提及參考法規中沒有出現的政府機關、申訴程序或法律程序。
"""

RETRIEVAL_HINTS: dict[Category, str] = {
    "deposit": "租賃住宅 押金返還 抵充債務 點交 扣除",
    "termination": "租賃契約 提前終止 退租 違約金",
    "repair": "租賃住宅 修繕責任 損壞 維修費用",
}


def build_prompt(question: str, matches: list[dict[str, Any]]) -> str:
    context_blocks = []
    for rank, match in enumerate(matches, start=1):
        metadata = match["metadata"]
        context_blocks.append(
            "\n".join(
                (
                    f"[來源 {rank}]",
                    f"法規名稱：{metadata['law_name']}",
                    f"條號：{metadata['article']}",
                    f"官方連結：{metadata['source_url']}",
                    match["document"],
                )
            )
        )

    contexts = "\n\n".join(context_blocks)
    return f"""使用者問題：
{question}

參考法規：
{contexts}

請依下列格式回答：
1. 問題摘要
2. 相關規定與白話說明（必須標示來源編號）
3. 建議處理方式
4. 免責聲明

不要列出參考資料清單，系統會另外顯示來源。
/no_think"""
