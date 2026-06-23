# 台灣租屋法律 RAG 助理

本專題是一套以台灣官方法規為資料來源的本地 RAG 問答系統，支援以下三類租屋問題：

- 押金扣除與返還
- 提前退租與違約金
- 房屋損壞與修繕責任

系統使用 `BAAI/bge-m3` 檢索相關法條，再交由 Ollama 中的 `Qwen3 8B Q4_K_M` 產生繁體中文回答。回答會附上法規名稱、條號、條文內容與官方連結。

> 本系統提供的是法律資訊，不是正式法律意見。法規可能修正，重要決定應核對官方資料或諮詢專業人士。

## 技術堆疊

| 項目 | 技術 |
|---|---|
| LLM | Qwen3 8B Q4_K_M |
| LLM Runtime | Ollama |
| Embedding | BAAI/bge-m3 |
| Vector DB | ChromaDB |
| Backend | FastAPI |
| Frontend | Gradio |
| Package Manager | uv |
| Python | 3.13 |

預設由 Ollama 使用 GPU 執行 Qwen，`bge-m3` 則在 CPU 執行，避免兩個模型競爭 GPU VRAM。

## 系統架構

```text
瀏覽器
  |
  v
Gradio (:7860)
  |  POST /ask
  v
FastAPI (:8000)
  |
  +--> 關鍵字範圍判斷
  |      deposit / termination / repair
  |
  +--> bge-m3 將問題轉為向量
  |      |
  |      v
  |    ChromaDB 取回候選法條
  |      |
  |      v
  |    租屋章節 metadata 過濾，保留 Top-3
  |
  +--> 組合問題、法條與引用編號 Prompt
         |
         v
       Ollama / Qwen3 8B
         |
         v
       結構化回答與引用來源
```

### 資料處理流程

#### 法規資料來源

本專題使用政府資料開放平臺的[「中文法規_法律資料檔下載」](https://data.gov.tw/dataset/18289)，資料由法務部資訊處提供，內容為全國法規資料庫收錄的中文法律資料，提供 XML 與 ZIP 格式下載，更新頻率為每月一次。

下載後的完整 XML 保存為 `data/law.xml`。`scripts/prepare_rag_data.py` 會依「法規名稱」篩選，只保留本專題需要的三部法規：

- 民法
- 租賃住宅市場發展及管理條例
- 消費者保護法

腳本再依 XML 原始節點順序將每條法條轉為一筆 RAG document，保留法規名稱、條號、章節、最新異動日期及官方法規網址，輸出至 `data/rental_laws.json`。

```text
data/law.xml
    |
    +--> scripts/xml_to_json.py（通用 XML 轉 JSON 工具）
    |
    +--> scripts/prepare_rag_data.py
            |
            v
       data/rental_laws.json
       一條法條一筆 {id, document, metadata}
            |
            v
       scripts/build_index.py build
            |
            v
       chroma_db/（1,499 筆向量）
```

`scripts/prepare_rag_data.py` 直接讀取 XML，以保留「編、章、節、款、目」與法條的正確順序。

## 安裝

### 1. 系統需求

- Linux
- Python 3.13
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/download)
- 建議使用 NVIDIA GPU；本專題開發環境為 RTX 5060 Ti 16GB

### 2. 安裝 Python 依賴

在專案根目錄執行：

```bash
uv sync
```

這會依照 `pyproject.toml` 與 `uv.lock` 建立 `.venv` 並安裝固定版本的依賴。

專案亦提供 `requirements.txt`，供不使用 uv 的環境參考；正式重現仍建議使用 `uv sync`。

### 3. 下載本地 LLM

```bash
ollama pull qwen3:8b
ollama list
```

`ollama list` 應顯示 `qwen3:8b`。若 Ollama 沒有以系統服務執行，可手動啟動：

```bash
ollama serve
```

## 建立資料與索引

專案已包含整理後的 `data/rental_laws.json` 與 `chroma_db/` 時，可以跳過本節。

若要從 `data/law.xml` 重新產生資料：

```bash
uv run python -m scripts.prepare_rag_data
```

預期輸出：

```text
文件總數：1499
- 民法：1374 條
- 消費者保護法：77 條
- 租賃住宅市場發展及管理條例：48 條
```

重新建立 ChromaDB 索引：

```bash
uv run python -m scripts.build_index build
```

第一次執行會下載 `BAAI/bge-m3`。在開發機器上，CPU 建立 1,499 筆索引約需數分鐘。

測試 Top-3 檢索：

```bash
uv run python -m scripts.build_index query "房東不退押金"
```

## 啟動系統

確認 Ollama 已啟動後，開啟兩個終端機。

終端機 1，啟動 FastAPI：

```bash
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

終端機 2，啟動 Gradio：

```bash
uv run python -m frontend.gradio_app
```

可使用以下網址：

| 介面 | 網址 |
|---|---|
| Gradio App | http://127.0.0.1:7860 |
| Swagger UI | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/health |

若 FastAPI 不在預設位置，可在啟動 Gradio 前設定：

```bash
RAG_API_URL=http://127.0.0.1:9000 uv run python -m frontend.gradio_app
```

其他可調整項目列在 `.env.example`。程式從環境變數讀取設定；若要使用該檔，可先將需要的值匯入 shell 環境。

## API

### 健康檢查

```http
GET /health
```

正常回應：

```json
{
  "status": "ok",
  "ollama": true,
  "vector_db": true,
  "model": "qwen3:8b",
  "document_count": 1499
}
```

### 法律資訊問答

```http
POST /ask
Content-Type: application/json
```

請求：

```json
{
  "question": "房東不退押金，可以嗎？"
}
```

回應主要欄位：

```json
{
  "in_scope": true,
  "category": "deposit",
  "answer": "模型回答",
  "sources": [
    {
      "rank": 1,
      "law_name": "租賃住宅市場發展及管理條例",
      "article": "第 7 條",
      "source_url": "https://law.moj.gov.tw/..."
    }
  ],
  "model": "qwen3:8b"
}
```

## 自動測試

先啟動 FastAPI，再執行：

```bash
uv run python tests/smoke_test.py
```

範圍分類單元測試不需要啟動 API：

```bash
uv run python -m unittest tests.test_scope -v
```

測試包含 7 題範圍內與 3 題範圍外問題，自動檢查：

- API 是否回傳 HTTP 200
- 回答是否為非空字串
- 範圍內問題是否至少包含一筆來源
- 範圍外問題是否回傳 `in_scope=false` 且沒有來源

實際驗收結果：

```text
測試總結：10/10 通過，0 題失敗
```

## 展示

三個展示案例與口頭展示順序請參考 [DEMO.md](DEMO.md)。案例涵蓋押金、提前退租與漏水修繕三類功能。

## 專案結構

```text
.
├── app/
│   ├── api/
│   │   └── routes.py       # /health、/ask 與例外處理
│   ├── core/
│   │   ├── config.py       # 路徑、模型與環境變數
│   │   └── prompts.py      # System prompt 與檢索提示
│   ├── models/
│   │   └── schemas.py      # Pydantic API contracts
│   ├── services/
│   │   ├── scope.py        # 問題範圍判斷
│   │   ├── retriever.py    # bge-m3 與 ChromaDB
│   │   ├── ollama_client.py
│   │   └── rag_service.py  # RAG 流程編排
│   └── main.py             # FastAPI app 入口
├── frontend/
│   └── gradio_app.py       # Gradio 使用者介面
├── scripts/
│   ├── build_index.py
│   ├── prepare_rag_data.py
│   └── xml_to_json.py
├── data/
│   ├── law.xml             # 原始官方法規資料
│   ├── law.json            # XML 的完整 JSON 版本
│   └── rental_laws.json    # 一條法條一筆的 RAG 資料
├── chroma_db/              # 持久化向量索引
├── tests/
│   ├── test_scope.py       # 範圍判斷單元測試
│   └── smoke_test.py       # 10 題整合測試
├── .env.example
├── DEMO.md                 # 展示案例
├── workflow_log.md         # Agent 協作紀錄
├── pyproject.toml
├── requirements.txt
└── uv.lock
```

## 限制

- 僅支援押金、提前退租與修繕責任，不回答其他法律領域。
- 範圍判斷採關鍵字規則，可能無法識別過度含蓄的問法。
- 系統只使用法規資料，未納入裁判書、函釋或個別契約內容。
- 法規資料是固定快照，不會自動同步最新修法。
- 本地 LLM 仍可能錯誤解讀或補充來源中沒有的內容，使用者應核對畫面所列官方條文。
- 系統為單輪問答，不保存對話歷史。
