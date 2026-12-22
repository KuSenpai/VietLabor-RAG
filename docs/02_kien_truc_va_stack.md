# 02 — Kiến trúc, tiếng Việt, tech stack & đánh giá

Đề tài: **Trợ lý tra cứu pháp luật lao động có trích dẫn điều khoản** ([VietLabor-RAG](https://github.com/KuSenpai/VietLabor-RAG)).

Nguyên tắc thiết kế: **mỗi thành phần phải giải thích được trong 1 phút phỏng vấn**. Không thêm lớp trừu tượng nào mà baseline chưa chứng minh là cần.

---

## 1. Kiến trúc tổng thể

```mermaid
flowchart TD
    subgraph OFF["Offline — chạy 1 lần / khi cập nhật văn bản"]
        A1[vbpl.vn: HTML/DOCX văn bản luật] --> A2[Ingestion<br/>tải, chuẩn hoá Unicode NFC,<br/>chuẩn hoá vị trí dấu]
        A2 --> A3[Structural chunking<br/>Chương → Điều → Khoản → Điểm<br/>+ breadcrumb + metadata]
        A3 --> A4[metadata.json<br/>số hiệu, hiệu lực, bị sửa đổi bởi]
        A3 --> A5[Dense embedding<br/>Vietnamese_Embedding / bge-m3]
        A3 --> A6[Tách từ underthesea<br/>→ BM25 index]
        A5 --> VS[(Qdrant local mode<br/>vector + payload)]
        A6 --> BM[(BM25 index<br/>file pickle)]
    end

    subgraph ON["Online — mỗi câu hỏi"]
        U[Người dùng - Gradio UI] --> AG{Agent loop<br/>LLM + tool calling<br/>tối đa N bước}
        AG -->|search_law| R1[Hybrid retrieval]
        R1 --> VS
        R1 --> BM
        R1 --> F[RRF fusion top-30]
        F --> RR[Cross-encoder rerank<br/>Vietnamese_Reranker → top-5]
        RR --> AG
        AG -->|get_article| VS
        AG -->|check_validity| A4
        AG -->|calculate| CALC[Máy tính an toàn<br/>AST, không eval]
        AG --> MEM[(Short-term memory<br/>lịch sử hội thoại đã rút gọn)]
        MEM --> AG
        AG --> CK[Citation check<br/>trích dẫn phải nằm trong context đã lấy]
        CK -->|hợp lệ| U
        CK -->|thiếu căn cứ| REF[Từ chối / hỏi lại] --> U
    end

    subgraph EVAL["Evaluation harness"]
        E1[Zalo Legal 2021<br/>retrieval benchmark] --> E3[Hit@k, MRR@10, Recall@k]
        E2[Bộ test tự tạo ≥ 60 câu] --> E4[Citation acc., faithfulness,<br/>relevance, refusal acc., latency]
    end
    R1 -.-> E3
    AG -.-> E4
```

Luồng một câu hỏi: *"Tôi làm 4 năm, lương 12 triệu, công ty cho nghỉ vì cắt giảm. Tôi được bao nhiêu tiền?"*

1. Agent nhận câu hỏi, lập kế hoạch ngắn: (a) tìm điều luật về trợ cấp mất việc làm, (b) tìm cách tính thời gian làm việc để tính trợ cấp, (c) tính tiền.
2. Gọi `search_law` 1–2 lần, đọc kết quả, thấy "theo quy định tại Điều 46…" → gọi `get_article`.
3. Gọi `calculate` với biểu thức đã rút ra từ điều luật.
4. Gọi `check_validity` cho các văn bản sẽ trích dẫn.
5. Sinh câu trả lời có trích dẫn → citation check → trả về.

---

## 2. Agent & tools

### Cách cài vòng lặp agent

Dùng **một vòng lặp tool-calling tự viết (~150–250 dòng)** qua API tương thích OpenAI (Gemini, Groq, OpenRouter, Ollama đều có endpoint kiểu OpenAI, nên đổi provider chỉ cần đổi `base_url` + `model`). Lý do và phương án thay thế xem mục 4.

- **Planning:** prompt hệ thống yêu cầu model viết kế hoạch ngắn (danh sách bước) trước khi gọi tool; vòng lặp dừng khi model trả lời cuối hoặc đạt `MAX_STEPS = 6`. Không làm planner/executor tách rời: chỉ thêm khi error analysis cho thấy cần.
- **Memory:** chỉ có **short-term**: giữ K lượt gần nhất; lượt cũ hơn được LLM tóm tắt thành 1 đoạn. Bỏ qua long-term memory (vector memory về người dùng) vì bài toán tra cứu không cần, mà còn thêm rủi ro lưu dữ liệu cá nhân.
- **Guardrails:** citation check, ngưỡng rerank score để từ chối, disclaimer.

### Danh sách tool

| Tool | Làm gì | Input | Output | Khi nào agent gọi |
|---|---|---|---|---|
| `search_law` | Hybrid search (BM25 + dense, RRF) → rerank → top-k | `query: str`, `top_k: int = 5`, `doc_ids: list[str] \| None` (lọc theo văn bản) | Danh sách `{chunk_id, doc_id, so_hieu, dieu, khoan, breadcrumb, text, rerank_score}` | Mọi câu hỏi nội dung pháp lý; gọi nhiều lần với query con khi câu hỏi có nhiều ý |
| `get_article` | Lấy **nguyên văn 1 Điều** (mọi khoản) theo định danh | `doc_id: str`, `dieu: int` | `{doc_id, so_hieu, dieu, title, full_text}` hoặc `not_found` | Khi chunk đang đọc có tham chiếu "Điều X", "khoản Y Điều X"; hoặc khi chunk chỉ là 1 khoản mà cần ngữ cảnh cả Điều |
| `check_validity` | Tra metadata hiệu lực (lấy từ vbpl.vn lúc ingest) | `doc_id: str` | `{status: "con_hieu_luc" \| "het_hieu_luc" \| "het_hieu_luc_mot_phan", effective_date, amended_by: [...]}` | Trước khi trích dẫn một văn bản trong câu trả lời cuối |
| `calculate` | Tính biểu thức số học an toàn (parse bằng `ast`, chỉ cho phép + − × ÷, số, ngoặc) | `expression: str`, `explanation: str` | `{result: float}` hoặc lỗi | Câu hỏi có con số: trợ cấp, lương làm thêm giờ, số ngày phép |

Bỏ qua (YAGNI): web search (dễ lấy nguồn không chính thống, phá tính kiểm chứng), tool "so sánh văn bản", multi-agent. Chỉ thêm khi bộ test cho thấy lỗi mà 4 tool trên không xử lý được.

### Citation check (không cần LLM)

Câu trả lời cuối yêu cầu định dạng trích dẫn `[doc_id:dieu:khoan]`. Code parse các trích dẫn và kiểm tra từng cái có nằm trong tập chunk mà tool đã trả về trong lượt này không. Trích dẫn "bịa" → yêu cầu model sửa 1 lần → vẫn sai thì bỏ câu đó và báo thiếu căn cứ. Đây là một metric rẻ và khách quan (**citation precision**).

---

## 3. Vấn đề riêng của tiếng Việt

### 3.1 Chuẩn hoá Unicode & dấu

- **NFC vs NFD:** văn bản trích từ PDF/DOCX có thể ở dạng tổ hợp (NFD: `a` + dấu rời). Hai chuỗi nhìn giống hệt nhưng khác byte → BM25 không khớp. Xử lý: `unicodedata.normalize("NFC", text)` cho cả corpus lẫn query.
- **Vị trí dấu kiểu cũ/mới:** `hoà`/`hòa`, `thuỷ`/`thủy`, `khoẻ`/`khỏe`. Văn bản luật cũ và query người dùng không nhất quán. Xử lý: một bảng ánh xạ nhỏ về một kiểu chuẩn (khoảng vài chục cặp `oà/òa, oá/óa, uỷ/ủy…`), áp cho cả index và query.
- **Query không dấu** ("tro cap thoi viec"): BM25 trên văn bản có dấu sẽ hụt. Cách rẻ nhất: bước viết lại query (query rewriting) bằng LLM vốn đã có trong agent: hướng dẫn model khôi phục dấu trước khi gọi `search_law`. Đo bằng 5–10 câu không dấu trong bộ test. Phương án nặng hơn (index thêm trường bỏ dấu) chỉ làm nếu số liệu cho thấy cần.

### 3.2 Tách từ (word segmentation)

Tiếng Việt tách theo **âm tiết** bằng khoảng trắng, nhưng đơn vị nghĩa là **từ** ("người lao động", "hợp đồng"). Ảnh hưởng:

| Thành phần | Cần tách từ? | Ghi chú |
|---|---|---|
| BM25 | **Nên**, cần đo | So sánh 2 cách: (a) token âm tiết + bigram âm tiết, (b) `underthesea.word_tokenize`. Đây là một ablation nhỏ, dễ kể khi phỏng vấn. |
| Dense embedding họ bge-m3 (Vietnamese_Embedding, bge-m3) | Không | Dùng tokenizer subword của XLM-R; đưa văn bản thô (đã NFC). |
| `bkai-foundation-models/vietnamese-bi-encoder` | Có, input phải được tách từ bằng pyvi **[cần kiểm tra trên model card]** | Một lý do không chọn nó làm mặc định: dễ lệch tiền xử lý giữa lúc index và lúc query. |

Thư viện: `underthesea` (trên PyPI hiện mô tả là "Agentic AI Toolkit" từ v9.3.0, có `word_tokenize`; **[cần kiểm tra]** phiên bản & tốc độ), `pyvi` (nhẹ, nhanh; **[cần kiểm tra]** còn được bảo trì không).

### 3.3 Viết tắt & thuật ngữ

Văn bản luật và người dùng dùng viết tắt khác nhau: NLĐ (người lao động), NSDLĐ (người sử dụng lao động), HĐLĐ, BHXH, BHTN. Xử lý: từ điển viết tắt nhỏ (~30 mục) để **mở rộng query trước BM25**. Dense model thường tự hiểu được, nên đây là lợi ích chủ yếu cho BM25: đo bằng ablation.

### 3.4 Chunking văn bản pháp lý

Văn bản QPPL có cấu trúc cứng: `Phần → Chương → Mục → Điều → Khoản (1., 2.) → Điểm (a), b))`. **Không dùng fixed-size chunking** vì nó cắt ngang khoản, mất nghĩa "trừ trường hợp quy định tại điểm b".

Quy tắc:

1. Parse bằng regex theo tiêu đề: `^Chương [IVXLC]+`, `^Điều \d+\.`, `^\d+\.` (khoản), `^[a-zđ]\)` (điểm). Nguồn HTML từ vbpl.vn dễ parse hơn PDF; **tránh PDF scan** (cần OCR).
2. **Đơn vị chunk = 1 Điều.** Nếu Điều dài hơn ngưỡng (ví dụ ~400 token, đo bằng tokenizer của embedding model) thì tách theo **Khoản**; Điểm luôn đi cùng Khoản cha.
3. **Breadcrumb** gắn đầu mỗi chunk, ví dụ `Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Điều 35. Quyền đơn phương chấm dứt hợp đồng lao động của người lao động > Khoản 1`. Breadcrumb cải thiện cả BM25 lẫn dense vì một khoản riêng lẻ thường thiếu chủ ngữ.
4. **Metadata** mỗi chunk: `doc_id, so_hieu, ten_van_ban, loai_van_ban, ngay_ban_hanh, ngay_hieu_luc, tinh_trang, chuong, dieu, khoan, tham_chieu: [(doc, dieu)]` (tham chiếu chéo trích bằng regex `[Đđ]iều \d+`, dùng cho `get_article`).
5. **Văn bản sửa đổi, bổ sung** (ví dụ "Sửa đổi khoản 2 Điều 7 như sau:…"): MVP chỉ ghi quan hệ `amended_by` vào metadata để `check_validity` cảnh báo; **không** tự hợp nhất văn bản (bài toán khó, để future work, có thể dùng văn bản hợp nhất nếu vbpl.vn cung cấp **[cần kiểm tra]**).

Kiểm tra chất lượng chunking: lấy ngẫu nhiên 30 chunk, đọc bằng mắt, đếm lỗi cắt sai. Ghi tỷ lệ vào README.

### 3.5 Chọn embedding model

Ứng viên chính là các model fine-tune từ **BAAI/bge-m3** (đa ngôn ngữ, 1024 chiều). Theo model card của `AITeamVN/Vietnamese_Embedding`, model này đạt 0.8181 trên chỉ số tổng hợp của họ so với 0.6822 của bge-m3 gốc. Đây là **số tự báo cáo của tác giả**, nên dự án sẽ **tự đo lại** trên Zalo Legal và bộ test riêng. Đó chính là một kết quả đáng đưa vào CV.

---

## 4. Tech stack miễn phí: so sánh & lựa chọn

Ký hiệu: ✅ = chọn, 🔁 = dự phòng.

### 4.1 LLM (sinh câu trả lời + tool calling)

| Lựa chọn | Giới hạn gói miễn phí | Rủi ro |
|---|---|---|
| ✅ **Google Gemini API (AI Studio)**: dòng Flash/Flash-Lite, ví dụ `gemini-3.5-flash-lite` (trang Models chính thức) | Google **không công bố bảng số cố định**; xem giới hạn RPM/TPM/RPD theo từng model trong AI Studio. Các nguồn thứ ba báo số khác nhau **[cần kiểm tra trong AI Studio]**. Các model hạng Pro được báo là không còn trong free tier **[cần kiểm tra]**. | Giới hạn thay đổi không báo trước; dữ liệu gửi qua gói miễn phí có thể được dùng để cải thiện sản phẩm **[cần kiểm tra điều khoản]** (corpus là luật công khai nên chấp nhận được, nhưng không gửi dữ liệu cá nhân). |
| 🔁 **Groq** (OpenAI-compatible, ví dụ `openai/gpt-oss-120b`) | Không cần thẻ; giới hạn theo từng model, xem trang Limits trong console. Một nguồn thứ ba (theo docs ngày 15/09/2026): gpt-oss-120b 30 RPM, 1K RPD, 8K TPM. Một nguồn khác nói từ 14/12/2026 giới hạn ngày giảm còn 100 request/model **[cần kiểm tra]**. | TPM thấp → context dài (5 chunk luật) dễ chạm trần; danh sách model đổi thường xuyên. |
| **OpenRouter** (model `:free`) | 20 RPM; 50 request/ngày nếu đã mua dưới 10 USD credit (1.000/ngày nếu ≥ 10 USD, nhưng như vậy là tốn tiền) | 50 req/ngày không đủ chạy eval; chất lượng & sự có mặt của model free không ổn định. |
| **Ollama local** (ví dụ `qwen3:4b`, `qwen3:8b`) | Không giới hạn; tốn RAM: qwen3:8b Q4 cần khoảng 6–8 GB theo nguồn thứ ba **[cần kiểm tra trên máy bạn]** | Chất lượng tiếng Việt & tool calling của model nhỏ **chưa có benchmark** → phải tự đo; chậm trên CPU; không deploy được lên Space miễn phí một cách thực tế. |

**Chọn:** Gemini Flash-Lite/Flash cho app; Groq làm fallback khi bị 429 (cùng giao diện OpenAI nên chỉ là 1 `try/except`). Ollama dùng khi dev offline và làm thí nghiệm phụ "model local có đủ dùng không".

### 4.2 Embedding

| Lựa chọn | Giới hạn / chi phí | Rủi ro |
|---|---|---|
| ✅ **`AITeamVN/Vietnamese_Embedding`** (fine-tune bge-m3, 1024 chiều, max 2048 token) | Chạy local, ~568M tham số **[cần kiểm tra]**; CPU embed được corpus vài nghìn chunk, corpus Zalo 61k nên dùng GPU miễn phí | **License không nhất quán**: model card ghi Apache 2.0, trang repo ghi CC-BY-NC-4.0 → chỉ dùng phi thương mại, ghi rõ trong README. Số liệu benchmark do tác giả tự báo cáo. |
| 🔁 **`BAAI/bge-m3`** | Local, cùng kích thước | Yếu hơn ở miền luật Việt theo model card trên (cần tự đo); **dùng làm baseline**. |
| `bkai-foundation-models/vietnamese-bi-encoder` | Local, nhỏ hơn | Cần tách từ pyvi ở input **[cần kiểm tra]**. |
| Gemini API `gemini-embedding-001` / `gemini-embedding-2` | Miễn phí có rate limit **[cần kiểm tra]**; `embedding-001` được báo ngừng ngày 14/05/2028 (nguồn thứ ba) | Embed 61k chunk sẽ chạm rate limit; phụ thuộc mạng; tên model chưa thống nhất giữa trang pricing và trang models **[cần kiểm tra]**. |

### 4.3 Reranker

| Lựa chọn | Giới hạn / chi phí | Rủi ro |
|---|---|---|
| ✅ **`AITeamVN/Vietnamese_Reranker`** (fine-tune bge-reranker-v2-m3, ~0.6B, Apache 2.0) | Local | Chậm trên CPU khi rerank 30 cặp dài → phải đo latency, có thể giảm xuống top-20 hoặc cắt độ dài passage. Max length báo khác nhau giữa các bản mirror (2048 vs 2304) **[cần kiểm tra]**. |
| 🔁 **`BAAI/bge-reranker-v2-m3`** | Local, cùng kích thước | Baseline đa ngôn ngữ. |
| Không rerank | 0 chi phí | Là một mốc so sánh bắt buộc: rerank phải chứng minh được giá trị bằng MRR tăng so với latency tăng. |

### 4.4 Vector DB / retrieval

| Lựa chọn | Giới hạn | Rủi ro |
|---|---|---|
| ✅ **Qdrant ở local mode** (`qdrant-client` lưu vào thư mục, không cần server) | Không giới hạn ngoài RAM/đĩa; nếu cần server: Qdrant Cloud free 1 node, 1 GB RAM, 0.5 vCPU, 4 GB disk (docs chính thức) | Free cluster có thể bị tạm dừng khi không hoạt động (nguồn thứ ba) **[cần kiểm tra]**. Local mode không dành cho tải lớn (không quan trọng ở đây). |
| 🔁 **Chroma** (chromadb 1.5.x, **[cần kiểm tra]** bản mới nhất) | Local, đơn giản nhất | Hybrid BM25 phải tự làm ngoài; API đổi khá nhiều qua các bản lớn. |
| FAISS + numpy | Local | Phải tự lưu metadata/payload, tự lọc theo `doc_id`. |

**BM25:** thư viện `rank_bm25` (hoặc tự viết, ~40 dòng) trên token đã tách từ. **Fusion:** Reciprocal Rank Fusion (`score = Σ 1/(60 + rank)`), khoảng 10 dòng, không cần chỉnh trọng số. Giải thích được hoàn toàn khi phỏng vấn.

### 4.5 Framework agent

| Lựa chọn | Ưu | Nhược / rủi ro |
|---|---|---|
| ✅ **Vòng lặp tự viết + SDK `openai` (OpenAI-compatible)** | Hiểu từng dòng; đổi provider bằng `base_url`; dễ log trace & đếm token; không phụ thuộc API framework hay đổi | Tự viết retry, parse tool call, giới hạn bước (khoảng 200 dòng) |
| 🔁 **LangGraph** (bản mới nhất thấy được 1.2.24 ngày 20/11/2026 qua mirror PyPI **[cần kiểm tra trên pypi.org]**) | Từ khoá phổ biến trong JD; có sẵn checkpointer cho memory, state graph | Thêm một lớp trừu tượng phải học; khó debug hơn; dễ thành "demo framework" |
| LlamaIndex | Ingestion/retrieval dựng sẵn | Che mất chính những phần (chunking, hybrid, rerank) mà dự án muốn thể hiện |

**Lý do chọn tự viết:** câu hỏi phỏng vấn kinh điển là *"agent của bạn quyết định gọi tool thế nào?"*, và trả lời bằng chính code của mình mạnh hơn "LangGraph lo phần đó". Nếu muốn có từ khoá LangGraph trên CV, port vòng lặp sang LangGraph ở tuần 6 (khoảng 1 ngày) và ghi lại so sánh.

### 4.6 UI

| Lựa chọn | Ưu | Nhược |
|---|---|---|
| ✅ **Gradio** (≥ 6.15.0, vì các bản trước có lỗ hổng CVE-2026-48545 cookie injection) | `ChatInterface` có sẵn; hiển thị trace tool call; chạy native trên HF Spaces | Tuỳ biến giao diện hạn chế |
| 🔁 **Streamlit** | Quen thuộc, dễ làm dashboard eval | Deploy miễn phí trên Streamlit Cloud RAM thấp (xem 4.7) |

### 4.7 Deploy

| Lựa chọn | Giới hạn gói miễn phí | Rủi ro |
|---|---|---|
| ✅ **Hugging Face Spaces, CPU Basic** | 2 vCPU, 16 GB RAM, miễn phí; ngủ sau 48h không hoạt động, có người truy cập sẽ tự khởi động lại; không chỉnh được thời gian ngủ | Cold start lâu (tải 2 model ~0.6B); CPU chậm cho rerank; có báo cáo lỗi quota trên CPU Basic chưa có tài liệu giải thích **[cần kiểm tra]** |
| 🔁 **Streamlit Community Cloud** | RAM khoảng 690 MB–2.7 GB (bản chụp tài liệu 02/2024, có thể đã đổi); ngủ sau 12h không có traffic | Không đủ RAM cho embedding + reranker 0.6B → phải gọi embedding qua API |
| Local + video demo | Không giới hạn | Nhà tuyển dụng không tự thử được; luôn nên có video dự phòng |

### Stack đã chọn (tóm tắt)

| Phần | Chọn | Dự phòng |
|---|---|---|
| LLM | Gemini Flash-Lite/Flash (AI Studio) | Groq `gpt-oss-120b`; Ollama `qwen3` khi offline |
| Embedding | `AITeamVN/Vietnamese_Embedding` | `BAAI/bge-m3` (baseline) |
| Reranker | `AITeamVN/Vietnamese_Reranker` | `BAAI/bge-reranker-v2-m3` |
| Vector DB | Qdrant local mode + BM25 (`rank_bm25`) + RRF | Chroma |
| Tách từ | `underthesea` | `pyvi` |
| Agent | Vòng lặp tự viết + SDK `openai` | LangGraph |
| UI | Gradio | Streamlit |
| Deploy | HF Spaces CPU Basic | Video demo |
| Eval | Script tự viết + LLM-as-judge (provider khác với LLM sinh) | Ragas **[cần kiểm tra phiên bản & tên metric hiện tại]** |

---

## 5. Đánh giá

### 5.1 Hai tầng đánh giá

| Tầng | Dữ liệu | Đo cái gì |
|---|---|---|
| **Retrieval benchmark** | Zalo Legal 2021 (bản HF GreenNode, khoảng 788 query, khoảng 61k tài liệu theo card MTEB) | Hit@1/5/10, MRR@10, Recall@10 cho từng cấu hình retrieval |
| **End-to-end** | Bộ test tự tạo ≥ 60 câu trên corpus luật lao động của app | Retrieval + chất lượng câu trả lời + hành vi agent + latency |

### 5.2 Cách tạo bộ test tiếng Việt (mục tiêu 70 câu, tối thiểu 60 sau lọc)

Mỗi dòng trong `eval/testset.jsonl`:

```json
{"id": "q017", "type": "multi_hop", "question": "...", "gold": [{"doc_id": "45/2019/QH14", "dieu": 46}], "reference_answer": "...", "answerable": true, "source": "synthetic_filtered"}
```

| Loại | Số câu | Cách tạo |
|---|---|---|
| Tra cứu 1 điều (single-hop) | 25 | LLM sinh câu hỏi từ chunk ngẫu nhiên (chunk nguồn = gold). Prompt yêu cầu **diễn đạt như người dân**, không chép nguyên văn từ luật (tránh BM25 khớp chữ dễ dàng). Lọc thủ công, bỏ câu mơ hồ. |
| Tình huống thực tế | 15 | **Tự viết tay** từ các tình huống hay gặp (nghỉ việc, thử việc, thai sản, làm thêm giờ); tự tra gold bằng tay trên vbpl.vn. |
| Nhiều bước (multi-hop / tham chiếu chéo) | 10 | Chọn các Điều có tham chiếu "theo quy định tại Điều X"; câu hỏi cần cả 2 điều. |
| Có tính toán | 8 | Trợ cấp thôi việc/mất việc, lương làm thêm giờ, ngày phép theo thâm niên; đáp án số tính tay. |
| Không có căn cứ trong corpus (unanswerable) | 8 | Câu về luật khác (giao thông, đất đai) hoặc chi tiết không có trong văn bản → đáp án đúng là **từ chối**. |
| Không dấu / viết tắt | 4 | Biến thể của các câu trên ("NLĐ nghi viec ko bao truoc…"). |

Quy trình chống "tự chấm mình": viết bộ test **trước** khi tinh chỉnh pipeline; chia 20 câu làm **dev set** (được nhìn để sửa prompt) và ≥ 40 câu **test set** (chỉ chạy khi chốt cấu hình). Ghi tỷ lệ câu synthetic bị loại khi lọc.

### 5.3 Metric

| Metric | Định nghĩa | Cách tính |
|---|---|---|
| **Hit@k** | Tỷ lệ câu có ≥ 1 chunk gold (khớp `doc_id + dieu`) trong top-k | Code, không cần LLM |
| **MRR@10** | Trung bình 1/rank của chunk gold đầu tiên | Code |
| **Citation precision** | Tỷ lệ trích dẫn trong câu trả lời thuộc tập gold hoặc thực sự chứa thông tin được nêu | Phần khớp gold bằng code; phần còn lại LLM-judge |
| **Faithfulness** | Tỷ lệ mệnh đề trong câu trả lời được context hỗ trợ | LLM-judge: tách câu trả lời thành mệnh đề, chấm từng mệnh đề có/không được hỗ trợ. Judge dùng **provider khác** LLM sinh (ví dụ sinh bằng Gemini, chấm bằng Groq) để giảm thiên vị tự chấm. Kiểm tra judge: tự chấm tay 20 câu, báo cáo tỷ lệ đồng thuận. |
| **Answer relevance** | Câu trả lời có giải quyết đúng câu hỏi | LLM-judge thang 1–5 có rubric viết sẵn |
| **Answer correctness (câu tính toán)** | Đúng số (sai số ≤ 1%) | Code |
| **Refusal accuracy** | Từ chối đúng câu unanswerable, không từ chối nhầm câu answerable | Code (phát hiện câu từ chối bằng chuỗi mẫu cố định trong prompt) |
| **Latency** | p50/p95 thời gian end-to-end; tách riêng retrieval, rerank, LLM | `time.perf_counter()` quanh từng bước |
| **Chi phí** | Số LLM call & token trung bình mỗi câu | Đếm từ response `usage` |

### 5.4 So sánh baseline vs cải tiến (ablation theo bậc)

Mỗi bậc chỉ thay **một** yếu tố so với bậc trước:

| Cấu hình | Mô tả |
|---|---|
| V0 | BM25 (token âm tiết) + LLM trả lời 1 lần (naive RAG) |
| V1 | V0, BM25 trên token đã tách từ + từ điển viết tắt |
| V2 | Dense only (bge-m3) |
| V3 | Dense only (Vietnamese_Embedding) |
| V4 | Hybrid RRF (BM25 tốt nhất + dense tốt nhất) |
| V5 | V4 + rerank |
| V6 | V5 + agent (tools, planning, citation check) |

Quy tắc chạy để kết quả đáng tin:

- `temperature = 0`, cố định prompt, model & phiên bản, **cache response** theo hash(input) để chạy lại không tốn quota và tái lập được.
- Báo cáo **theo cặp** trên cùng bộ câu: số câu V(n+1) thắng / hoà / thua V(n). Với khoảng 40 câu test, chênh vài phần trăm có thể là nhiễu, nên kèm **bootstrap 95% CI** (resample câu hỏi 1.000 lần, khoảng 10 dòng numpy).
- Error analysis: phân loại thủ công 15 câu sai của cấu hình tốt nhất (retrieval miss / chunk sai / LLM suy diễn sai / tính sai / từ chối nhầm), đưa bảng này vào README. Đây thường là phần người phỏng vấn đánh giá cao nhất.
- **Ngân sách quota:** ước tính 60 câu × 7 cấu hình × khoảng 3 call cho phần agent + judge → vài trăm đến hơn 1.000 request. Chỉ V0, V4, V5, V6 cần LLM sinh câu trả lời trên toàn bộ tập; V1–V3 chỉ cần đo retrieval (không tốn LLM). Rải lần chạy qua nhiều ngày nếu RPD thấp.

---

## Nguồn tham khảo

- Gemini: [Rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) · [Models](https://ai.google.dev/gemini-api/docs/models) · [Pricing](https://ai.google.dev/gemini-api/docs/pricing?authuser=3) · [Thảo luận free tier](https://discuss.ai.google.dev/t/gemini-api-rate-limits-free-tier/125968) · [Activepieces (thứ ba)](https://www.activepieces.com/blog/gemini-api-rate-limits-for-every-tier-in-2026.md) · [aifreeapi (thứ ba)](https://www.aifreeapi.com/en/posts/google-gemini-api-free-tier)
- Groq: [Rate limits](https://console.groq.com/docs/rate-limits) · [Community FAQ](https://community.groq.com/t/is-there-a-free-tier-and-what-are-its-limits/790) · [apidog (thứ ba)](https://apidog.com/blog/groq-api-free/) · [Activepieces về thay đổi 14/12/2026 (thứ ba)](https://www.activepieces.com/blog/groq-free-tier-daily-request-limits-2026-guide.md)
- OpenRouter: [Limits](https://openrouter.ai/docs/api/reference/limits.md) · [Zendesk](https://openrouter.zendesk.com/hc/en-us/articles/39501163636379) · [Free variants](https://www.openrouter.ai/docs/guides/routing/model-variants/free)
- Ollama: [Tool calling](https://docs.ollama.com/capabilities/tool-calling) · [Qwen3 trên Ollama (thứ ba)](https://www.promptquorum.com/prompt-bites/can-you-run-qwen3-on-ollama)
- Embedding/Reranker: [AITeamVN/Vietnamese_Embedding](https://huggingface.co/AITeamVN/Vietnamese_Embedding) · [AITeamVN/Vietnamese_Reranker](https://huggingface.co/AITeamVN/Vietnamese_Reranker) · [VN-MTEB (arXiv 2507.21500)](https://arxiv.org/pdf/2507.21500) · [ViRanker (arXiv 2509.09131)](https://arxiv.org/pdf/2509.09131)
- Qdrant: [Create cluster (free tier)](https://qdrant.tech/documentation/cloud/create-cluster) · [Pricing](https://qdrant.tech/pricing.md)
- Chroma: [PyPI](https://pypi.org/project/chromadb/) · LangGraph: [mirror PyPI](https://simple-repository.app.cern.ch/project/langgraph) · [Changelog](https://docs.langchain.com/oss/python/releases/changelog.md)
- Gradio: [Changelog](https://gradio.app/changelog) · [CVE-2026-48545](https://osv.dev/vulnerability/CVE-2026-48545)
- HF Spaces: [Spaces overview](https://huggingface.co/docs/hub/en/spaces-overview) · [GPU/hardware](https://huggingface.co/docs/hub/main/spaces-gpus) · [Quota CPU Basic (forum)](https://discuss.huggingface.co/t/cpu-basic-spaces-hitting-quota-limits-despite-unlimited-hosting-inconsistent-behavior-with-restart-and-factory-rebuild/175681)
- Streamlit: [Resource limits](https://docs.streamlit.io/knowledge-base/deploy/resource-limits) · [Manage your app](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app)
- underthesea: [PyPI](https://pypi.org/project/underthesea)
- RAG metrics: [NVIDIA NeMo — RAG metrics (bọc Ragas)](https://docs.nvidia.com/nemo-platform/latest/documentation/evaluate-models/metrics/rag-metrics)
