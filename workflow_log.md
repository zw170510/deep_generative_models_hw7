# 階段一：發想與企劃
## Prompt:
> *作業概述
> 本作業作為「深度生成模型」課程的總結，評估對大型語言模型 (LLM) 與擴散模型 (Diffusion Models) 或流匹配 (Flow Matching) 技術的綜合掌握程度。專題需高度依賴 AI Agent 與程式碼生成工具，涵蓋從題目發想、系統架構設計、任務拆解到程式碼實作的全週期。最終需產出具備完整功能性與展示介面 (App) 的生成式 AI 專題。
>
> *核心技術要求
> 專題必須包含以下技術之具體應用（至少涵蓋其一並鼓勵兩者結合）：
>
> Large Language Models (LLMs)：涵蓋 Prompt Engineering、RAG 架構、API 呼叫或本機開源模型推論。
> Diffusion / Flow Matching Models：影像、音訊或 3D 生成，涵蓋 ControlNet、LoRA 權重掛載、Pipeline 客製化或推論加速。
>
> *專題執行步驟 (Agent Workflow)
> 請依循以下由 Agent 輔助的開發流程，並完整記錄互動與生成過程：
>
> 階段一：發想與企劃 給予 Agent 初始 Context，要求其生成專題提案，確立專題目標、核心功能與預期整合之技術堆疊。
> 階段二：架構設計與任務拆解 利用 Agent 將選定題目拆解為具體的實作任務，定義系統架構、前後端介接方式與 API 資料交換格式。
> 階段三：程式碼生成與實作 使用 CLI 工具或 IDE 的 Agent 實作核心邏輯。開發者需擔任系統規劃者，提供精確 Context（例如特定框架版本或環境依賴），引導 Agent 撰寫訓練、微調或推論腳本，並處理除錯過程。
> 階段四：介面封裝與總結 指示 Agent 快速生成 Gradio、Streamlit 或前端框架介面，整合模型推論後端為可互動之 App，並利用 Agent 輔助撰寫技術文件。
>
> 我正在執行上述的階段一，我想做的是台灣法律諮詢的 LLM (不包含影像生成模型)，給我一個專題提案，確立專題目標、核心功能與預期整合之技術堆疊。
## Codex response:
<details><summary>2 previous messages</summary>

> 我會先把題目收斂成一個「可展示、可評估、且不把模型包裝成律師」的專題，再確認台灣官方法規與司法資料來源，讓提案後續能自然銜接 RAG 實作。
>
> <details><summary>Searched the web</summary>
>
> <details><summary>Searched the web</summary>
>
> - Searched the web for `site:law.moj.gov.tw 全國法規資料庫 開放資料 API ...`
>
> </details>
>
> </details>
</details>

# 專題提案：法導航 Taiwan Legal Navigator

## 一、專題定位

「法導航」是一套以台灣現行法規為基礎的 **RAG 法律資訊輔助系統**。使用者可用日常語言描述租屋、勞資或消費爭議，系統會：

1. 分析事件與爭點。
2. 檢索相關法規及裁判資料。
3. 以容易理解的繁體中文說明。
4. 提供具體的後續處理清單。
5. 顯示引用來源，讓使用者核對原文。

系統定位是「法律資訊整理與就醫式分流」，而不是取代律師提供法律意見。

---

## 二、專題背景與動機

一般民眾遇到法律問題時，常面臨以下困難：

- 不知道應該搜尋哪一部法律。
- 法律條文難以理解。
- 搜尋結果很多，但無法判斷是否與自己的情況相關。
- 一般 LLM 可能引用不存在的條文或使用過期法規。
- 法律問題通常包含姓名、財務、犯罪紀錄等敏感資料。

因此，本專題將透過 RAG 讓 LLM 回答前先檢索官方資料，並要求回答附上法規名稱、條號、資料日期及來源連結，降低模型幻覺。

---

## 三、專題目標

### 核心目標

建立一個能針對台灣常見生活法律問題，產生「有來源、可核對、易理解」回答的法律資訊 App。

### 技術目標

- 實作完整 RAG 流程。
- 處理中文法規的切分、索引與檢索。
- 結合法規與裁判書的混合檢索。
- 透過 Prompt Engineering 限制模型回答格式。
- 建立條文引用與幻覺檢測機制。
- 比較純 LLM 與 RAG 系統的回答品質。

### 建議範圍

不要一開始涵蓋所有台灣法律。MVP 建議限定三類：

- 租屋糾紛
- 勞資爭議
- 消費爭議

這三類生活化、展示效果明確，也容易建立測試題目。

---

## 四、目標使用者

- 遇到日常法律問題的一般民眾
- 希望快速找到法規依據的學生
- 法律扶助或客服單位的第一線人員
- 想先整理案情，再尋求專業協助的使用者

---

## 五、核心功能

### 1. 自然語言法律問答

例如：

> 房東說退租後牆壁有污漬，所以不退押金，這樣合理嗎？

系統先辨識案件類型、當事人關係與法律爭點，再檢索相關資料。

### 2. 引導式案情蒐集

當資訊不足時，系統不直接猜測，而是詢問：

- 是否有書面契約？
- 押金是多少？
- 是否有入住及退租照片？
- 房東主張的修繕費用是多少？

### 3. RAG 法規檢索

從官方資料中搜尋：

- 相關法規
- 具體條文
- 法規修正日期
- 必要時的相關裁判

主要資料來源可採用法務部法規資料及[司法院資料開放平臺](https://opendata.judicial.gov.tw/)。司法院另提供需要帳號驗證的[裁判書開放 API](https://opendata.judicial.gov.tw/api/Newses/42/file)。

### 4. 結構化回答

回答固定包含：

- 案情摘要
- 可能的法律爭點
- 相關法規與條文
- 白話說明
- 建議保留的證據
- 可採取的後續行動
- 不確定因素
- 官方資料來源
- 非正式法律意見聲明

### 5. 行動清單產生

依案件類型產生可執行步驟，例如：

1. 保存租約、匯款紀錄及照片。
2. 以書面要求房東列出扣款依據。
3. 尋求地方政府消費爭議或租屋諮詢管道。
4. 情況複雜時尋求律師或法律扶助。

### 6. 引用驗證

系統自動檢查：

- 回答中的法規是否存在。
- 條號是否存在於檢索內容。
- 回答是否包含無來源的確定性結論。
- 法規資料是否可能過期。

### 7. 隱私保護

輸入介面提醒使用者不要提供姓名、身分證字號或完整地址，並在送入模型前進行個資遮罩。台灣個資範圍包含姓名、聯絡方式、財務及其他可識別個人的資料，部分敏感資料受到更嚴格規範，因此不宜永久保存原始案件內容。[臺灣高等檢察署說明](https://www.tph.moj.gov.tw/4421/4475/632364/1271900/)

---

## 六、系統運作流程

```text
使用者描述案情
      ↓
個資偵測與遮罩
      ↓
案件分類與爭點抽取
      ↓
產生法規檢索查詢
      ↓
Hybrid Search：關鍵字 + 向量檢索
      ↓
Reranker 重新排序
      ↓
LLM 根據檢索內容生成回答
      ↓
條文引用與可信度檢查
      ↓
App 顯示回答、來源與行動清單
```

---

## 七、預期技術堆疊

| 層級 | 建議技術 |
|---|---|
| 程式語言 | Python 3.11 |
| App | Streamlit 或 Gradio |
| LLM | OpenAI API，或本機 Qwen/Llama 系列模型 |
| Embedding | `BAAI/bge-m3` |
| Reranker | `BAAI/bge-reranker-v2-m3` |
| RAG Framework | LlamaIndex 或 LangChain |
| 向量資料庫 | ChromaDB；進階版可用 Qdrant |
| 關鍵字檢索 | BM25 |
| 資料處理 | BeautifulSoup、Pydantic、Pandas |
| 後端 API | FastAPI |
| 測試 | pytest、RAGAS 或自訂評分腳本 |
| 部署 | Docker、Hugging Face Spaces 或雲端 VM |

建議採用 **BM25 + Embedding + Reranker**。法規名稱與條號適合關鍵字搜尋，語意相近的生活描述則適合向量搜尋。

---

## 八、資料設計

每一段法規資料可保存：

```json
{
  "law_name": "民法",
  "article": "第 XXX 條",
  "content": "條文內容",
  "effective_date": "YYYY-MM-DD",
  "source_url": "官方來源",
  "category": "租屋",
  "version": "資料版本"
}
```

法規應依「條」切分，而不是任意依字數切分，並保留法律名稱、章節、條號及施行日期。

---

## 九、系統評估方式

準備約 50 至 100 題人工測試集，比較：

- 無 RAG 的 LLM
- 僅向量搜尋的 RAG
- Hybrid Search + Reranker 的完整系統

評估指標：

- 法規檢索 Recall@K
- 條文引用正確率
- 無依據法律敘述比例
- 回答是否忠於檢索內容
- 法律專業者或助教人工評分
- 回答完整性與可讀性
- 平均回應時間

---

## 十、預期成果

1. 可互動的台灣法律資訊問答 App。
2. 法規蒐集、清理與索引程式。
3. RAG 推論後端。
4. 法條來源與引用驗證功能。
5. 個資遮罩及安全提示。
6. 純 LLM 與不同 RAG 方法的比較報告。
7. Agent 協作紀錄、系統文件及展示影片。

---

## 十一、專題亮點

- 不只是聊天機器人，而是可追溯來源的法律 RAG 系統。
- 同時展示 Prompt Engineering、資料工程、檢索及 LLM 推論。
- 透過條文引用驗證降低法律幻覺。
- 具有實際社會應用價值。
- 範圍可控，適合在課程專題時程內完成。
- 後續可擴充裁判檢索、案件時間線及文件摘要。

**一句話摘要：**

> 法導航是一套以台灣官方法規為知識來源，能分析生活法律問題、引用具體條文並提供後續行動清單的可驗證 RAG 法律資訊助理。
## Prompt:
> 目前提案還是有點發散，由於我時間有限，幫我再收斂題目，尤其評估指標不用太多，因為我不是法律專業也沒有認識的人可以詢問，確保程式能運行即可。
## Codex response:
建議把題目縮到單一情境：**台灣租屋押金與退租糾紛 RAG 助理**。不做裁判書、不涵蓋所有法律，也不需要法律專家評分。

# 收斂後專題提案

## 專題名稱

**租屋法小幫手：台灣租屋押金與退租糾紛 RAG 問答系統**

## 專題目標

建立一個可執行的 Gradio App。使用者輸入租屋問題後，系統從預先整理的台灣租屋相關法規中檢索條文，再由 LLM 產生包含法規來源的白話回答。

本專題重點是展示：

- LLM API 呼叫
- Prompt Engineering
- RAG 檢索流程
- 可互動 App

不追求提供正式法律意見。

## 問題範圍

只處理以下三類問題：

1. 押金是否可以被扣除
2. 提前退租與違約金
3. 房屋損壞及修繕責任

超出範圍的問題，例如刑事、離婚或勞資爭議，系統直接回答：

> 本系統目前僅支援租屋押金、提前退租與修繕責任問題。

這能有效控制資料量與模型回答範圍。

## 核心功能

### 1. 租屋問題輸入

使用者以自然語言描述問題，例如：

> 我提前兩個月退租，房東可以沒收全部押金嗎？

### 2. 法規檢索

從本地法規資料中找出最相關的 3 段內容。

資料只需要收集：

- 《民法》租賃相關條文
- 《住宅租賃定型化契約應記載及不得記載事項》
- 官方住宅租賃契約範本中的相關規定

不納入裁判書，避免資料清理和法律解讀過度複雜。

### 3. LLM 產生回答

回答固定包含：

```text
問題摘要
可能相關的規定
白話說明
建議處理方式
參考來源
免責聲明
```

### 4. 引用來源

顯示法規名稱、條號或段落名稱，以及官方來源連結。

### 5. 範圍限制

先由簡單的關鍵字或 LLM 分類器判斷問題是否屬於支援範圍，避免回答其他法律問題。

---

# 簡化系統架構

```text
使用者輸入問題
      ↓
問題範圍判斷
      ↓
Embedding 向量檢索
      ↓
取回最相關的 3 段法規
      ↓
LLM 根據法規生成回答
      ↓
Gradio 顯示回答與來源
```

不需要加入：

- 裁判書 API
- Reranker
- Agent 多步推理
- 使用者帳號
- 對話資料庫
- 模型微調
- 法律專家評分

---

# 技術堆疊

| 項目 | 技術 |
|---|---|
| 語言 | Python |
| 介面 | Gradio |
| LLM | OpenAI API 或其他相容 API |
| Embedding | OpenAI Embedding API |
| 向量資料庫 | ChromaDB |
| RAG | 自行撰寫簡單流程，或使用 LlamaIndex |
| 資料格式 | JSON |
| 環境管理 | `requirements.txt`、`.env` |

若以「最快完成」為目標，建議使用：

```text
Python + Gradio + OpenAI API + ChromaDB
```

---

# 簡化評估方式

不做複雜的法律正確性評估，只準備約 **10 題固定測試題**，檢查三件事：

| 指標 | 判定方式 |
|---|---|
| 程式可運行率 | 10 題中有多少題成功產生回答 |
| 檢索成功率 | 回答是否至少找到一筆法規來源 |
| 引用完整率 | 回答是否顯示法規名稱及來源連結 |

另外加入 3 題範圍外問題，確認系統會拒絕回答。

這些結果可以直接用程式自動統計，不需要法律背景。

---

# 最低完成版本

專題只要完成以下項目即可展示：

1. 約 20 至 40 段租屋法規資料。
2. 建立 ChromaDB 向量索引。
3. 使用者可在 Gradio 輸入問題。
4. 系統能檢索法規並呼叫 LLM。
5. 回答包含白話說明與來源。
6. 範圍外問題會被拒絕。
7. 10 題測試腳本能輸出成功率。

## 一句話題目摘要

> 建立一套針對台灣租屋押金、提前退租及修繕責任的 RAG 問答 App，讓 LLM 根據本地法規資料產生附有來源的白話回答。

這個規模足以呈現完整生成式 AI 流程，同時相當適合時間有限的課程專題。
## Prompt:
> 我想用本地的模型，我的 GPU 是 RTX 5060 ti (16GB) ，有建議的模型嗎？就我所知有一些針對繁體中文微調的開源模型。
## Codex response:
<details><summary>4 previous messages</summary>

> 我會依照 16GB 顯存、繁體中文能力與法律 RAG 的實際需求，查一下目前可取得的模型與授權，再給你一個能直接落地的選擇，而不是只列模型排行榜。
>
> <details><summary>Searched the web</summary>
>
> <details><summary>Searched the web</summary>
>
> - Searched the web for `site:huggingface.co TAIDE LX 8B Chat model card traditional Chinese ...`
>
> </details>
>
> </details>
>
> 方向其實很明確：16GB 顯存最適合 7B–8B 模型的 4-bit 量化版。對這個作業，我會優先選「整體推理與指令遵循較新」的模型，再把台灣法規知識交給 RAG；繁中微調模型適合作為比較組，不必因題目是台灣法律就直接把它當唯一首選。
>
> <details><summary>Searched the web</summary>
>
> <details><summary>Searched the web</summary>
>
> - Searched the web for `site:ollama.com/library qwen3 8b ollama ...`
> - Searched the web for `site:huggingface.co/Qwen Qwen3.5-9B model card ...`
>
> </details>
>
> </details>
</details>

可以，但我不建議因為是台灣法律，就只看「繁中微調」標籤。法律知識應由 RAG 提供；生成模型更重要的是繁中表達、指令遵循與根據引用內容作答的能力。

## 首選：Qwen3 8B

建議使用：

```text
Qwen3 8B Instruct
Q4_K_M 量化
Ollama 推論
```

理由：

- 8B 的 Q4_K_M 約 5.2GB，16GB VRAM 很充裕。
- 繁體中文表達與指令遵循能力不錯。
- Apache 2.0 授權。
- Ollama 已提供官方版本，安裝最簡單。
- 剩餘顯存可留給 KV cache 與 Embedding。
- 模型支援思考與非思考模式；RAG 問答建議關閉長篇思考，降低延遲。

[Qwen3 8B 模型資訊](https://huggingface.co/Qwen/Qwen3-8B)、[Ollama Qwen3 8B](https://ollama.com/library/qwen3%3A8b)

直接執行：

```bash
ollama pull qwen3:8b
ollama run qwen3:8b
```

Prompt 尾端可以加入：

```text
/no_think
```

讓它直接根據檢索條文回答。

## 想嘗試更新模型：Qwen3.5 9B

Qwen3.5 9B 是較新的選擇，官方模型為 Apache 2.0，語言與推理能力更強，但模型與推論工具都比較新，可能需要較新的 Ollama、CUDA 驅動或 Transformers。[官方模型頁](https://huggingface.co/Qwen/Qwen3.5-9B)

建議使用 4-bit 版，不要下載約 19GB 的 BF16 版：

```bash
ollama pull qwen3.5:9b
ollama run qwen3.5:9b
```

由於你的作業重點是「確保能運行」，我的排序是：

1. **先完成 Qwen3 8B**
2. 有時間再把 Qwen3.5 9B 換入測試
3. 不要一開始花時間處理新模型相容性

## 台灣繁中模型

### TAIDE Llama 3.1 8B

TAIDE 使用台灣繁中資料持續預訓練，適合台灣用語及繁中對話。官方版本約 8.5B、支援長上下文，但下載前需要接受 TAIDE 授權條款。[TAIDE 官方模型頁](https://huggingface.co/taide/Llama-3.1-TAIDE-LX-8B-Chat)

優點：

- 台灣語言與文化適配較好
- 輸出通常較符合台灣用語
- 很適合作為專題比較模型

缺點：

- 授權與下載流程較麻煩
- 整體推理能力不一定勝過較新的 Qwen
- Ollama 整合不像 Qwen 那麼直接

### Breeze 7B Instruct

聯發科 Breeze 專門強化繁體中文，並擴充繁中詞彙表，採 Apache 2.0 授權。[Breeze 7B Instruct](https://huggingface.co/MediaTek-Research/Breeze-7B-Instruct-v1_0)

它能運行，但模型世代較舊。除非你想展示「台灣模型」，否則不會是我的首選。

### Taiwan-LLM 7B

也是台灣繁中模型，Apache 2.0 授權，已有 GGUF 量化版本，但同樣屬於較早期模型。[Taiwan-LLM 7B](https://huggingface.co/yentinglin/Taiwan-LLM-7B-v2.0-chat)

適合作為比較組，不建議作為主要模型。

## 最終建議配置

```text
生成模型：Qwen3 8B Q4_K_M
推論服務：Ollama
Embedding：BAAI/bge-m3
向量資料庫：ChromaDB
介面：Gradio
```

`bge-m3` 支援多語言、最長 8192 tokens，適合中文法規檢索。[模型頁](https://huggingface.co/BAAI/bge-m3)

為了避免顯存競爭，可讓 Embedding 在 CPU 執行；你的法規只有數十段，建立索引的速度仍然足夠。

## 顯存設定

16GB VRAM 不建議直接載入 BF16 版：

| 量化方式 | 大約占用 | 建議 |
|---|---:|---|
| BF16 8B–9B | 16–20GB 以上 | 不建議 |
| Q8 | 9–11GB | 可用 |
| Q6 | 7–9GB | 可用 |
| Q4_K_M | 5–7GB | 最推薦 |

因此，最穩妥的方案就是：

> **Qwen3 8B Q4_K_M 作為主要模型，TAIDE 8B 作為可選比較模型，法規正確性全部交由 RAG 與 Prompt 約束。**
# 階段二：架構設計與任務拆解
## Prompt:
> 那就使用 Qwen3 8B Q4_K_M 吧，接著進行階段二：架構設計與任務拆解
> 幫我將題目拆解為具體的實作任務，定義系統架構、前後端介接方式與 API 資料交換格式。
## Codex response:
## 一、專題範圍

**題目：台灣租屋押金與退租糾紛 RAG 問答系統**

僅支援：

1. 押金扣除與返還
2. 提前退租與違約金
3. 房屋損壞及修繕責任

不支援其他法律領域，也不處理裁判書或多輪案件分析。

---

## 二、技術架構

```text
┌────────────────────┐
│   Gradio Frontend   │
│ 問題輸入、結果顯示 │
└─────────┬──────────┘
          │ HTTP JSON
          ▼
┌────────────────────┐
│  FastAPI Backend    │
│                    │
│ 1. 輸入驗證        │
│ 2. 範圍判斷        │
│ 3. RAG 檢索        │
│ 4. Prompt 組合     │
│ 5. 呼叫 Ollama     │
└──────┬────────┬────┘
       │        │
       ▼        ▼
┌────────────┐ ┌─────────────────┐
│ ChromaDB   │ │ Ollama          │
│ 法規向量庫│ │ Qwen3 8B Q4_K_M │
└─────▲──────┘ └─────────────────┘
      │
┌─────┴──────────────┐
│ bge-m3 Embedding   │
│ 本機 CPU 推論      │
└────────────────────┘
```

## 三、元件職責

| 元件 | 職責 |
|---|---|
| Gradio | 接收問題、顯示回答與引用來源 |
| FastAPI | 驗證請求、執行完整 RAG 流程 |
| Scope Classifier | 判斷問題是否屬於三個支援範圍 |
| Retriever | 從 ChromaDB 取回最相關的 3 段法規 |
| Prompt Builder | 將問題與法規組合成固定 Prompt |
| Ollama Client | 呼叫本機 Qwen3 8B |
| Citation Validator | 檢查回答是否包含檢索到的來源 |
| Ingestion Script | 清理 JSON 法規並建立向量索引 |
| Smoke Test | 自動確認 API、檢索與模型皆可運作 |

---

## 四、資料流程

```text
1. 使用者輸入租屋問題
2. Gradio 呼叫 POST /api/v1/ask
3. FastAPI 驗證問題長度
4. 以關鍵字判斷是否在支援範圍
5. bge-m3 將問題轉為向量
6. ChromaDB 回傳最相關的 3 段法規
7. 將問題與法規內容放入 Prompt
8. Ollama 呼叫 Qwen3 8B，使用 /no_think
9. 後端整理回答與引用來源
10. Gradio 顯示結果
```

第一版採用單輪問答，不儲存對話紀錄。

---

## 五、專案目錄

```text
rental-law-assistant/
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── core/
│   │   ├── config.py
│   │   └── prompts.py
│   ├── models/
│   │   └── schemas.py
│   ├── services/
│   │   ├── scope.py
│   │   ├── retriever.py
│   │   ├── ollama_client.py
│   │   └── rag_service.py
│   └── main.py
├── frontend/
│   └── gradio_app.py
├── scripts/
│   └── build_index.py
├── data/
│   └── rental_laws.json
├── chroma_db/
├── tests/
│   ├── test_scope.py
│   └── smoke_test.py
├── .env.example
├── requirements.txt
└── README.md
```

`chroma_db/` 是產生的索引，不需手動編輯。

---

## 六、法規資料格式

`data/rental_laws.json`：

```json
[
  {
    "id": "civil-code-lease-001",
    "title": "民法",
    "article": "第 XXX 條",
    "category": "deposit",
    "content": "法規條文內容",
    "effective_date": "YYYY-MM-DD",
    "source_url": "https://官方來源網址"
  }
]
```

`category` 限定為：

```text
deposit     押金
termination 提前退租
repair      修繕責任
```

每一筆資料以完整條文或具有獨立意義的段落為單位，不再任意切割。

---

## 七、前後端 API

### 健康檢查

```http
GET /api/v1/health
```

回應：

```json
{
  "status": "ok",
  "ollama": true,
  "vector_db": true,
  "model": "qwen3:8b"
}
```

### 租屋問題查詢

```http
POST /api/v1/ask
Content-Type: application/json
```

請求：

```json
{
  "question": "我提前兩個月退租，房東可以沒收全部押金嗎？"
}
```

成功回應：

```json
{
  "in_scope": true,
  "category": "termination",
  "answer": "依照檢索到的規定，是否可以扣除押金仍需查看契約內容……",
  "sources": [
    {
      "id": "rental-contract-termination-001",
      "title": "住宅租賃定型化契約應記載及不得記載事項",
      "article": "提前終止租約相關規定",
      "content": "檢索到的法規內容",
      "source_url": "https://官方來源網址",
      "score": 0.87
    }
  ]
}
```

範圍外回應仍使用 HTTP 200：

```json
{
  "in_scope": false,
  "category": null,
  "answer": "本系統目前僅支援押金、提前退租與修繕責任問題。",
  "sources": []
}
```

### 錯誤回應

```json
{
  "error": {
    "code": "MODEL_UNAVAILABLE",
    "message": "無法連線至本機 Ollama 服務。"
  }
}
```

建議錯誤碼：

| HTTP 狀態 | 錯誤碼 | 情況 |
|---|---|---|
| 422 | `INVALID_QUESTION` | 問題為空或過長 |
| 503 | `MODEL_UNAVAILABLE` | Ollama 無法連線 |
| 503 | `VECTOR_DB_UNAVAILABLE` | 向量庫尚未建立 |
| 500 | `INTERNAL_ERROR` | 未預期錯誤 |

---

## 八、範圍判斷

第一版不另外呼叫 LLM，直接使用關鍵字：

```python
SCOPE_KEYWORDS = {
    "deposit": ["押金", "保證金", "扣押金", "退押金"],
    "termination": ["退租", "提前解約", "終止租約", "違約金"],
    "repair": ["修繕", "損壞", "漏水", "牆壁", "維修"]
}
```

只要命中任一類別便執行 RAG。這比增加一個分類模型更容易測試。

---

## 九、Prompt 規格

```text
你是台灣租屋法律資訊助理。

請只根據「參考資料」回答，不得自行補充不存在的法條。
若參考資料不足，請明確表示無法判斷。
使用繁體中文，不得宣稱提供正式法律意見。

回答格式：
1. 問題摘要
2. 相關規定
3. 白話說明
4. 建議處理方式
5. 免責聲明

使用者問題：
{question}

參考資料：
{contexts}

/no_think
```

溫度建議設定為 `0.2`，降低回答的隨機性。

---

## 十、具體任務拆解

### 任務 1：建立執行環境

- 安裝 Ollama
- 下載 `qwen3:8b`
- 建立 Python 虛擬環境
- 安裝 FastAPI、Gradio、ChromaDB、sentence-transformers
- 確認 GPU 推論正常

完成條件：Ollama 能產生繁中回答。

### 任務 2：建立法規資料

- 蒐集約 20 至 40 段官方資料
- 整理成統一 JSON 格式
- 加入分類與官方連結
- 手動檢查必填欄位

完成條件：所有資料均包含內容與來源。

### 任務 3：建立向量索引

- 載入 `bge-m3`
- 將法規內容轉成向量
- 寫入 ChromaDB
- 實作 Top-3 查詢

完成條件：輸入「房東不退押金」能取得押金相關資料。

### 任務 4：實作 RAG 後端

- 實作範圍判斷
- 實作向量檢索
- 建立 Prompt
- 呼叫 Ollama API
- 整理引用來源

完成條件：Python 函式可回傳結構化結果。

### 任務 5：建立 FastAPI

- 實作 `/health`
- 實作 `/ask`
- 加入 Pydantic 請求與回應模型
- 加入例外處理

完成條件：可透過 Swagger UI 測試 API。

### 任務 6：建立 Gradio 介面

介面只需要：

- 問題輸入框
- 送出按鈕
- 回答區域
- 引用來源區域
- 三個範例問題

完成條件：瀏覽器可完成一次完整問答。

### 任務 7：測試

準備：

- 7 題範圍內問題
- 3 題範圍外問題

自動檢查：

- API 是否成功回應
- 範圍內問題是否有來源
- 範圍外問題是否被拒絕
- 回答是否為非空字串

完成條件：10 題測試皆不造成程式錯誤。

### 任務 8：文件與展示

- 撰寫安裝方式
- 記錄系統架構
- 提供啟動指令
- 準備 3 個展示案例
- 記錄 Agent 協作過程

---

## 十一、建議實作順序

```text
Ollama 測試
→ 整理法規 JSON
→ 建立 ChromaDB
→ 完成單一 RAG Python 函式
→ 包裝 FastAPI
→ 製作 Gradio
→ 執行 10 題 smoke test
→ 撰寫文件
```

最重要的里程碑是先讓「問題 → 檢索 → Qwen → 附來源回答」在單一 Python 腳本中跑通，之後再封裝 API 與介面。

# 階段三：程式碼生成與實作

## 協作方式

本階段由開發者逐項指定任務、技術限制與完成條件，Codex 負責檢查工作區、產生程式碼、執行指令、除錯與驗收。每個任務完成後，開發者再依實際畫面或需求提出調整。

重要分工如下：

- 開發者決定專題方向、功能範圍、本地模型、法規來源與介面需求。
- Codex 根據現有環境選擇實作方式，並以終端指令實際驗證，不只提供範例程式碼。
- 遇到模型、套件或資料格式問題時，Codex先定位原因，再修改實作並重新驗收。
- 系統範圍與評估方式由雙方多次收斂，以「能在有限時間內完整運行」為優先。

## 任務 1：建立執行環境

### 開發者 Context

- 已安裝 Ollama。
- 已下載 `qwen3:8b`，並確認 RTX 5060 Ti 可執行 GPU 推論。
- 希望使用 `uv` 管理 Python 虛擬環境與依賴。

### Agent 實作

1. 檢查工作區後發現 `uv` 尚未安裝，專案目錄也沒有 `pyproject.toml`。
2. 安裝 `uv 0.11.23`。
3. 使用 Python 3.13.5 建立 `.venv`。
4. 建立 `pyproject.toml` 與 `uv.lock`。
5. 安裝 FastAPI、Gradio、ChromaDB、sentence-transformers，後續再加入 xmltodict、httpx 與 uvicorn。
6. 驗證主要套件可正常 import。

### 除錯紀錄

- 沙箱無法寫入預設 `~/.cache/uv`，因此工具執行時改用 `/tmp/uv-cache`。
- 沙箱無法直接連線 PyPI，取得允許後完成下載。
- PyTorch 在此環境未偵測到 CUDA，因此確定由 Ollama 使用 GPU，bge-m3 使用 CPU，避免阻礙專題。

## 任務 2：法規資料整理

### 開發者 Context

- 從全國法規資料取得約 25MB 的 UTF-8 XML。
- 希望先轉為 JSON，再只保留民法、租賃住宅市場發展及管理條例、消費者保護法。

### Agent 實作

1. 安裝 `xmltodict 1.0.4`。
2. 建立 `xml_to_json.py` 通用 CLI。
3. 成功將 `data/law.xml` 轉成約 23.2MB 的 `data/law.json`，共 1,345 部法規。
4. 建立 `prepare_rag_data.py`，輸出一條法條一筆的 `{id, document, metadata}`。
5. 保留法規名稱、條號、章節、最新異動日期與官方網址。
6. 略過空白與已刪除法條。

### 關鍵修正

檢查 JSON 後發現，xmltodict 會把交錯出現的「編章節」與「條文」拆成不同陣列，導致無法把法條正確對回章節。Agent 因此沒有直接從 `law.json` 產生 RAG 資料，而是使用 ElementTree 重新依 XML 節點順序解析。

### 結果

```text
民法：1374 條
消費者保護法：77 條
租賃住宅市場發展及管理條例：48 條
合計：1499 筆
```

## 任務 3：建立向量索引

### 開發者 Prompt 摘要

> 載入 bge-m3，將法規內容轉成向量，寫入 ChromaDB，並實作 Top-3 查詢。輸入「房東不退押金」時必須取得押金相關資料。

### Agent 實作

1. 建立 `rag_index.py`，提供 `build` 與 `query` 子命令。
2. 使用 `BAAI/bge-m3` 與 normalized embeddings。
3. 使用 ChromaDB cosine distance，分批寫入 1,499 筆資料。
4. 將索引持久化到 `chroma_db/`。
5. 加入資料格式、重複 ID、空查詢與索引是否存在的檢查。

### 實際驗收

- CPU 建立索引約 4 分 24 秒。
- 索引約 13MB。
- 「房東不退押金」Top-1 為租賃住宅市場發展及管理條例第 7 條。
- Top-3 亦包含第 12 條的押金扣除規定。

### 除錯紀錄

模型已下載後，Hugging Face 載入器仍嘗試對網路發出 HEAD 請求，造成離線查詢失敗。Agent 將載入策略改成優先 `local_files_only=True`，只有首次 build 且快取不存在時才下載。

## 任務 4：實作 RAG 後端

### 開發者 Prompt 摘要

> 實作範圍判斷、向量檢索、Prompt、Ollama API 呼叫與引用整理，Python 函式需回傳結構化結果。

### Agent 實作

1. 建立 `rag_service.py`。
2. 使用關鍵字規則分類 `deposit`、`termination`、`repair`。
3. 範圍外問題不做向量檢索、不呼叫 Qwen。
4. 使用固定系統 Prompt，要求只根據參考法規回答並標示 `[1]`、`[2]`、`[3]`。
5. 呼叫 Ollama `/api/chat`，模型為 `qwen3:8b`，`think=false`、temperature 0.2。
6. 使用 Pydantic 整理 `in_scope`、`category`、`answer`、`sources` 與 `model`。
7. 使用單例快取 bge-m3，避免每次請求重新載入模型。

### 檢索品質修正

首次實測押金問題時，第 2、3 筆候選誤中民法寄託與租賃服務業「營業保證金」。Agent 加入：

- 各分類的輕量 retrieval hints。
- 先取較多向量候選。
- 優先保留民法租賃節、租賃住宅條例第二章、消保法定型化契約與消費爭議章節。

修正後押金案例來源為條例第 12、7 條及民法租賃相關條文。

## 任務 5：建立 FastAPI

### 開發者 Prompt 摘要

> 實作 `/health`、`/ask`、Pydantic 請求與回應模型及例外處理，並可由 Swagger UI 測試。

### Agent 實作

1. 建立 `api.py`。
2. `/health` 檢查 Ollama、`qwen3:8b`、ChromaDB 與文件數量。
3. `/ask` 接收最長 2,000 字的問題，回傳 `RAGResult`。
4. 統一 422、503、500 錯誤格式。
5. 加入 Ollama、Vector DB 與 embedding model 的錯誤類型。
6. 使用 FastAPI 自動產生 Swagger `/docs` 與 OpenAPI schema。

### 除錯與驗收

- 當時 FastAPI 0.138、Starlette 1.3 與 in-process TestClient 在環境中發生相容性卡住。
- 安裝官方建議的 httpx2 後仍不穩定，因此改用真實 Uvicorn HTTP server 驗收。
- `/docs` 回傳 200，`/health` 顯示 `status=ok`、Ollama 可用、Vector DB 1,499 筆。
- 真實 `/ask`、空白問題 422、範圍外問題均通過。

## 任務 6：建立 Gradio 介面

### 開發者 Prompt 摘要

> 介面只需問題輸入、送出按鈕、回答、引用來源與三個範例問題。

### Agent 實作

1. 建立 `gradio_app.py`，由 Gradio server 呼叫 FastAPI `/ask`。
2. 引用來源顯示法規、條號、章節、向量距離與官方連結。
3. 條文內容使用可展開區塊，避免頁面過長。
4. 提供押金、提前退租與漏水修繕三個範例。
5. 加入 API 無法連線與後端錯誤訊息。

### 開發者回饋與調整

- 開發者認為 GUI 字體太小；Agent 放大標題、輸入、回答、按鈕與條文，並加入手機版樣式。
- Gradio 6 已將 CSS 參數移至 `launch()`，Agent依警告修正並讀取 `/config` 驗證 CSS 確實載入。
- 開發者希望範例移到輸入框上方；Agent 使用延後 render 的方式調整順序，驗證元件順序為標題、範例、輸入框、送出、回答、來源。

### 完整驗收

使用 Gradio Client 模擬按下送出按鈕，成功取得 Qwen 回答、三筆法規來源與官方網址。

## 任務 7：自動測試

### 開發者 Prompt 摘要

> 準備 7 題範圍內與 3 題範圍外問題，自動檢查 API、來源、拒絕行為與非空回答。

### Agent 實作

建立 `tests/smoke_test.py`，測試押金、退租、修繕、勞資、婚姻與交通問題。測試走真實 FastAPI、ChromaDB、bge-m3 與 Ollama，不使用 mock。

### 實際結果

```text
[01/10] PASS 押金返還
[02/10] PASS 押金扣款
[03/10] PASS 提前退租
[04/10] PASS 終止租約
[05/10] PASS 漏水修繕
[06/10] PASS 設備故障
[07/10] PASS 損壞扣押金
[08/10] PASS 勞資問題（範圍外）
[09/10] PASS 婚姻問題（範圍外）
[10/10] PASS 交通問題（範圍外）

測試總結：10/10 通過，0 題失敗
```

Agent 另將逐題輸出設為立即 flush，避免長時間推論時讓使用者誤以為測試卡住。

# 階段四：介面封裝與總結

## 任務 8：文件與展示

### 開發者 Prompt 摘要

> 撰寫安裝方式、記錄系統架構、提供啟動指令、準備三個展示案例並記錄 Agent 協作過程。

### Agent 產出

- `README.md`：專題說明、環境安裝、資料流程、系統架構、啟動、API、測試與限制。
- `DEMO.md`：押金、提前退租、漏水修繕三個實測案例與展示順序。
- `workflow_log.md`：補上任務 1–8 的協作、實作、除錯與驗收紀錄。

## 最終系統成果

```text
官方法規 XML
  -> 一條法條一筆的 RAG JSON
  -> bge-m3 / ChromaDB
  -> 範圍判斷與 Top-3 檢索
  -> Qwen3 8B 本地生成
  -> FastAPI
  -> Gradio App
  -> 10 題自動整合測試
```

專題最終實現完整的本地 LLM RAG 流程，並保留官方法規引用、互動介面、API、測試及 Agent 開發紀錄。

## 專案結構整理

開發者希望最終專案依責任拆分為 `app`、`frontend`、`scripts`、`data` 與 `tests`。Agent 將原本位於根目錄的單檔實作重構為：

- `app/core`：環境設定與 Prompt。
- `app/models`：Pydantic schemas。
- `app/services`：範圍判斷、檢索、Ollama client 與 RAG orchestration。
- `app/api` 與 `app/main.py`：FastAPI 路由及入口。
- `frontend`：Gradio App。
- `scripts`：資料轉換與向量索引 CLI。
- `tests`：scope 單元測試與 10 題 smoke test。

同時將 RAG 資料改名為 `data/rental_laws.json`，集中環境變數於 `.env.example`，並同步更新所有啟動與測試文件。重構後保留原有 ChromaDB，不需重新建立索引。

重構完成後再次執行 4 題 scope 單元測試、10 題真實 API smoke test 與 Gradio 端到端問答，結果全部通過。
