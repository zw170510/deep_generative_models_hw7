import html
from typing import Any

import gradio as gr
import httpx

from app.core.config import GRADIO_SERVER_NAME, GRADIO_SERVER_PORT, RAG_API_URL


EXAMPLE_QUESTIONS = [
    ["房東不退押金，說牆壁有髒污，可以嗎？"],
    ["租約還沒到期，我可以提前退租嗎？"],
    ["租屋處漏水，房東一直不修繕怎麼辦？"],
]

APP_CSS = """
.gradio-container {
    font-size: 18px !important;
    max-width: 1100px !important;
}
#app-header .prose {
    font-size: 19px !important;
    line-height: 1.7 !important;
}
#app-header h1 {
    font-size: 34px !important;
}
#question textarea {
    font-size: 20px !important;
    line-height: 1.6 !important;
}
#submit button {
    font-size: 19px !important;
    min-height: 48px !important;
}
#answer .prose,
#sources .prose {
    font-size: 20px !important;
    line-height: 1.75 !important;
}
#sources pre {
    font-size: 17px !important;
    line-height: 1.65 !important;
    white-space: pre-wrap !important;
}
#examples button,
#examples td {
    font-size: 18px !important;
}
@media (max-width: 640px) {
    .gradio-container {
        font-size: 17px !important;
    }
    #app-header h1 {
        font-size: 29px !important;
    }
    #question textarea,
    #answer .prose,
    #sources .prose {
        font-size: 18px !important;
    }
}
"""


def format_sources(sources: list[dict[str, Any]]) -> str:
    if not sources:
        return "目前沒有引用來源。"

    blocks = []
    for source in sources:
        rank = source["rank"]
        law_name = html.escape(source["law_name"])
        article = html.escape(source["article"])
        chapter = html.escape(source.get("chapter", ""))
        source_url = html.escape(source["source_url"], quote=True)
        content = html.escape(source["content"])
        distance = source.get("distance")

        block = [f"### [{rank}] [{law_name} {article}]({source_url})"]
        if chapter:
            block.append(f"**章節：** {chapter}")
        if distance is not None:
            block.append(f"**向量距離：** `{distance:.4f}`")
        block.append(
            "<details><summary>查看法規內容</summary>"
            f"<pre>{content}</pre></details>"
        )
        blocks.append("\n\n".join(block))
    return "\n\n---\n\n".join(blocks)


def parse_error(response: httpx.Response) -> str:
    try:
        data = response.json()
        return data.get("error", {}).get("message", response.text)
    except ValueError:
        return response.text or f"HTTP {response.status_code}"


def show_processing(question: str) -> tuple[str, str]:
    if not question.strip():
        return "請先輸入問題。", "目前沒有引用來源。"
    return (
        "## 處理中…\n\n正在載入模型並檢索相關法規，首次提問可能需要較長時間。",
        "正在準備引用來源，請稍候。",
    )


def ask_api(question: str) -> tuple[str, str]:
    question = question.strip()
    if not question:
        return "請先輸入問題。", "目前沒有引用來源。"

    try:
        response = httpx.post(
            f"{RAG_API_URL}/ask",
            json={"question": question},
            timeout=180.0,
        )
        response.raise_for_status()
        data = response.json()
    except httpx.HTTPStatusError as error:
        message = parse_error(error.response)
        return f"後端回傳錯誤：{message}", "目前沒有引用來源。"
    except httpx.HTTPError as error:
        return (
            f"無法連線至 RAG API：{error}",
            f"請確認 FastAPI 已在 {RAG_API_URL} 啟動。",
        )
    except ValueError:
        return "後端回傳的 JSON 格式不正確。", "目前沒有引用來源。"

    return data["answer"], format_sources(data.get("sources", []))


def create_app() -> gr.Blocks:
    with gr.Blocks(title="台灣租屋法律小幫手") as demo:
        gr.Markdown(
            "# 台灣租屋法律小幫手\n"
            "支援押金、提前退租與修繕責任問題。回答僅供法律資訊參考。",
            elem_id="app-header",
        )
        question = gr.Textbox(
            label="問題",
            placeholder="例如：房東不退押金，可以嗎？",
            lines=3,
            max_lines=6,
            elem_id="question",
            render=False,
        )
        gr.Examples(
            examples=EXAMPLE_QUESTIONS,
            inputs=question,
            label="範例問題",
            elem_id="examples",
        )
        question.render()
        submit = gr.Button("送出", variant="primary", elem_id="submit")
        answer = gr.Markdown(label="回答", elem_id="answer")
        sources = gr.Markdown(label="引用來源", elem_id="sources")

        click_event = submit.click(
            fn=show_processing,
            inputs=question,
            outputs=[answer, sources],
            queue=False,
            show_progress="hidden",
            api_visibility="private",
        )
        click_event.then(
            fn=ask_api,
            inputs=question,
            outputs=[answer, sources],
            show_progress="full",
            show_progress_on=[answer, sources],
            api_name="ask_api",
        )

        submit_event = question.submit(
            fn=show_processing,
            inputs=question,
            outputs=[answer, sources],
            queue=False,
            show_progress="hidden",
            api_visibility="private",
        )
        submit_event.then(
            fn=ask_api,
            inputs=question,
            outputs=[answer, sources],
            show_progress="full",
            show_progress_on=[answer, sources],
            api_name="ask_api_enter",
        )
    return demo


demo = create_app()


def main() -> None:
    demo.launch(
        server_name=GRADIO_SERVER_NAME,
        server_port=GRADIO_SERVER_PORT,
        show_error=True,
        css=APP_CSS,
    )


if __name__ == "__main__":
    main()
