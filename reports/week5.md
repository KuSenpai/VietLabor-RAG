# Báo cáo tuần 5: Giao diện, demo công khai, tối ưu cho CPU

Ngày: 21/12/2026

## Tóm tắt

- **Giao diện Gradio chạy được trên máy** (`app.py`, khoảng 80 dòng):
  - Khung chat hiển thị câu trả lời có trích dẫn, mỗi Điều được trích là một khối bấm mở ra nguyên văn.
  - Panel "Agent đã làm gì" hiện từng bước (tool, LLM, guard), số giây, token và model đã dùng.
  - Mỗi người dùng có memory riêng (`gr.State`).
- **Rerank là nút thắt trên CPU.** Đo trên CPU 2 luồng (giả lập Space CPU Basic): rerank top-20 mất **37 s mỗi lượt tìm (p50)**, trong khi mã hoá câu hỏi chỉ mất 0,5 s và BM25 + RRF mất 0,01 s.
  - V6b tìm trung bình 1,3 lượt mỗi câu, nên giữ rerank trên Space sẽ mất khoảng 50 s mỗi câu. Không dùng được.
- **Tắt rerank (V6b-nr) gần như không làm giảm chất lượng câu trả lời:**
  - Trên test: từ chối nhầm vẫn 0/39, số đúng vẫn 9/10. Hit giảm 1,00 → 0,92 (3 câu tìm ra Điều khác với đáp án chuẩn).
  - Trên holdout (16/19 câu đã chạy): không khác V6b ở cả 15 câu có đáp án.
  - Quyết định: **Space chạy V6b-nr**, máy có GPU vẫn chạy V6b. `app.py` tự chọn theo việc có GPU hay không.
- **Quota là rủi ro lớn nhất khi công khai demo:**
  - Trong lúc eval, Gemini báo đã **hết 500 request/ngày** (con số đọc từ thông báo lỗi của API). V6b gọi LLM khoảng 1,8 lần mỗi câu, tức chỉ khoảng 270 câu/ngày.
  - Khi đó Groq dự phòng từ chối request dài hơn **7.000 token/phút** (lỗi 413).
- **Không deploy được lên HF Spaces miễn phí.**
  - Khi tạo Space (21/12/2026), API trả 402: Space Gradio/Docker trên CPU Basic giờ cần gói PRO; chỉ Space tĩnh còn miễn phí.
  - Kế hoạch ở `docs/02_kien_truc_va_stack.md` ghi CPU Basic miễn phí; thông tin đó đã cũ.
  - Gói `space/` vẫn giữ lại, để dùng nếu sau này có PRO hoặc đổi nơi host.
- **Thay bằng Space tĩnh + video:**
  - **Link công khai:** https://huggingface.co/spaces/quocngo/tro-ly-luat-lao-dong
  - Trang có bảng kết quả đo và 8 câu mẫu là output thật của V6b, có trích dẫn mở được nguyên văn và trace từng bước. Trang không gọi LLM nên không tốn quota.
  - Video quay app thật: kịch bản ở `docs/kich_ban_video.md`, bạn tự quay.

## Kết quả so với deliverable

| Deliverable (theo `docs/03_lo_trinh_va_cv.md`) | Trạng thái |
|---|---|
| Gradio: câu trả lời + trích dẫn bấm mở nguyên văn Điều + panel "agent đã làm gì" | ✅ `app.py`, đã kiểm tra trên trình duyệt. Dùng `gr.Blocks` thay `ChatInterface` để đặt panel trace cạnh khung chat |
| Deploy HF Spaces CPU Basic | ⚠️ HF trả 402: Gradio Space trên CPU Basic cần PRO. Thay bằng **Space tĩnh** (miễn phí): https://huggingface.co/spaces/quocngo/tro-ly-luat-lao-dong |
| Đo cold start và latency p50/p95 trên Space | ⚠️ Không áp dụng cho Space tĩnh. Đã đo trên máy với CPU 2 luồng (bên dưới) |
| Video demo (dự phòng trong kế hoạch) | ⏳ Kịch bản `docs/kich_ban_video.md`; chờ bạn quay |
| Tối ưu latency (giảm top-k rerank, cắt độ dài passage) | ✅ Đã đo 4 mức rerank trên CPU; chọn tắt rerank và đã đo ảnh hưởng chất lượng |

## Giao diện (`app.py`)

- **Bố cục:**
  - Bên trái là khung chat, ô nhập, 4 câu ví dụ (có 1 câu không dấu) và nút "Cuộc hội thoại mới".
  - Bên phải là dòng thống kê (giây, số lượt gọi LLM và tool, token, model) và bảng trace từng bước.
- **Trích dẫn:**
  - Mỗi Điều trong câu trả lời là một khối `<details>`, bấm vào thì mở nguyên văn cả Điều.
  - Nội dung lấy bằng `agent.get_article`, chính tool mà agent dùng.
- **Lỗi API:**
  - Khi cả Gemini và Groq đều lỗi, khung chat báo lỗi thay vì treo.
  - Cảnh báo văn bản hết hiệu lực hiện ngay dưới dòng thống kê.
- **Minh bạch dữ liệu:** dòng chú thích nói rõ câu hỏi được gửi tới API Gemini/Groq và nhắc người dùng không nhập thông tin cá nhân.
- **Lỗi phát hiện nhờ xem giao diện:**
  - Nguyên văn Điều bị lặp dòng breadcrumb ("Bộ luật Lao động 2019 > Chương VI > Điều 98…") ở đầu mỗi chunk.
  - Lỗi này cũng có trong output của tool `get_article` mà LLM đọc, làm tốn token.
  - Đã sửa: bỏ dòng đầu của mỗi chunk khi ghép; thêm test `test_get_article_joins_chunks`.

## Latency trên CPU

Đo trên 20 câu dev, máy local, `CUDA_VISIBLE_DEVICES=-1`, `torch.set_num_threads(2)`, nhằm giả lập 2 vCPU của Space CPU Basic. CPU trên Space khác CPU máy này, nên số thật cần đo lại sau khi deploy **[cần kiểm tra]**.

| Bước (1 lượt `search_law`) | p50 (s) | p95 (s) |
|---|---|---|
| Mã hoá câu hỏi (Vietnamese_Embedding) | 0,49 | 1,53 |
| BM25 + RRF | 0,01 | 0,02 |
| Rerank top-20, cắt 512 token (cấu hình V5/V6b) | **37,42** | 41,46 |
| Rerank top-10, 512 token | 18,32 | 20,20 |
| Rerank top-10, 256 token | 11,29 | 12,45 |
| Rerank top-5, 512 token | 8,93 | 11,92 |

- Thời gian rerank tỉ lệ gần tuyến tính với số passage, nên ngay cả top-5 vẫn mất ~9 s mỗi lượt. Với 1,3 lượt mỗi câu, cộng ~3 s cho LLM, thì một câu mất ~15 s. Đây là lý do chọn tắt hẳn rerank thay vì giảm top-k.
- Cache embedding câu hỏi không cần: mã hoá chỉ mất 0,5 s.
- **Cold start (model đã có sẵn trên đĩa, CPU 2 luồng):** import mất 4,8 s; lượt tìm đầu (nạp model + index) mất 21,4 s; các lượt sau mất 0,27–0,38 s.
  - Trên Space còn phải tải model embedding lần đầu (khoảng 2,3 GB nếu ở fp32; con số này ước tính từ ~0,6 tỷ tham số, chưa đo) **[cần kiểm tra khi deploy]**.
- **RAM:** tiến trình `app.py` trên máy (có nạp cả reranker) dùng khoảng 3,3 GB theo `tasklist`. Space CPU Basic có 16 GB, nên đủ.

## Chất lượng khi tắt rerank (V6b-nr)

V6b-nr giống hệt V6b, chỉ khác `rerank_n=0`: kết quả lấy thẳng từ hybrid RRF. Chạy trên toàn bộ test (44 câu) và 16/19 câu holdout. 3 câu holdout còn lại (h17–h19, đều là câu ngoài phạm vi) chưa chạy được vì hết quota (xem "Sự cố").

**Test (44 câu):**

| Config | Hit | Trích dẫn trúng gold | Từ chối nhầm | Từ chối đúng | Số đúng | Thời gian tool p50 (s) | token/câu | LLM call/câu |
|---|---|---|---|---|---|---|---|---|
| V5 | 0,90 | 0,80 | 3/39 | 5/5 | 8/10 | | 2.131 | 1,07 |
| V6b | **1,00** | **0,83** | 0/39 | 5/5 | 9/10 | 1,35 (rerank GPU) | 4.945 | 1,64 |
| V6b-nr | 0,92 | 0,75 | 0/39 | 5/5 | 9/10 | 0,23 | 5.813 | 1,77 |

| V6b-nr so với | Metric | Chênh lệch | 95% CI | tăng/bằng/giảm |
|---|---|---|---|---|
| V6b | Hit | −0,08 | [−0,18; 0,00] | 0/36/3 |
| V6b | Trích dẫn trúng gold | −0,07 | [−0,17; +0,02] | 6/23/10 |
| V6b | Từ chối nhầm | 0,00 | | 0/39/0 |
| V6b | Số đúng | 0,00 | [−0,30; +0,30] | 1/8/1 |
| V5 | Từ chối nhầm | −0,08 | [−0,18; 0,00] | 0/36/3 |
| V5 | Hit | +0,03 | [−0,05; +0,10] | 2/36/1 |

**Holdout (16 câu đã chạy; 15 câu có đáp án, 9 câu có đáp số):** V6b-nr và V6b bằng nhau ở Hit (1,00), từ chối nhầm (0/15) và số đúng (9/9). Trích dẫn trúng gold 0,81 so với 0,84 (CI [−0,12; +0,07]).

- **Ba câu test mất Điều gốc khi tắt rerank** (t01 cho thuê lại lao động, t08 BHXH tự nguyện, t23 cắt lương thay kỷ luật).
  - Model vẫn trả lời và trích dẫn hợp lệ, nhưng dựa trên Điều liền kề chứ không phải Điều trong đáp án chuẩn.
  - Ví dụ t23: câu trả lời kết luận đúng (không được trừ lương), nhưng lấy căn cứ từ Điều về khấu trừ lương, không phải từ Điều cấm phạt tiền thay kỷ luật.
  - Đây là đúng loại lỗi rerank sinh ra để sửa: hybrid tìm được vùng đúng nhưng xếp sai Điều.
- **Không tăng từ chối nhầm:** khi không tìm thấy, agent tự tìm lại bằng từ khác. Bước nhắc tìm lại của V6b bù được phần lớn cho việc mất rerank.
- **Token tăng 18%** (5.813 so với 4.945): agent tìm thêm nhiều hơn một chút (1,77 so với 1,64 lượt gọi LLM).
- **Không so sánh thời gian end-to-end của lần chạy này.** Nhiều câu V6b-nr phải chờ Gemini báo 429 rồi thử lại, nên tổng thời gian bị đội lên. Cột "thời gian tool" chỉ đo phần retrieval, không bị ảnh hưởng.

## Sự cố

- **Gemini hết quota ngày giữa lúc eval.**
  - API trả 429 với nội dung: hết giới hạn 500 request/ngày của gói miễn phí cho `gemini-3.5-flash-lite`, gợi ý thử lại sau khoảng 1 giờ 52 phút.
  - Con số 500 request/ngày đọc trực tiếp từ thông báo lỗi ngày 21/12/2026. Hôm nay đã gọi nhiều: eval tuần 4, holdout và V6b-nr.
- **Groq dự phòng không xử lý được câu dài.** Ở h17, request 8.115 token bị Groq trả 413 vì vượt giới hạn 7.000 token đầu vào mỗi phút của `qwen/qwen3.8-27b` (gói miễn phí).
  - Khi Gemini hết quota, mọi câu cần ngữ cảnh dài sẽ lỗi. App báo lỗi cho người dùng chứ không treo.
- **Phí thời gian khi đã hết quota ngày.** `llm.chat` vẫn chờ 5 s rồi 10 s để thử lại Gemini trước khi chuyển sang Groq, tức mất ~15 s mỗi lượt gọi LLM.
  - Đã sửa: nếu lỗi 429 nói rõ hết quota theo ngày ("per day") thì báo `RateLimited` ngay để agent đổi provider. Thêm test `test_daily_quota_fails_fast`.

## Gói deploy (`space/`), chưa dùng được

Khi tạo Space, Hugging Face trả `402 Payment Required` kèm thông báo: Space tĩnh miễn phí cho mọi người, còn Space Gradio/Docker trên CPU Basic cần gói PRO. Lệnh tạo bị từ chối nên không có repo nào được tạo. Phần dưới giữ lại để dùng nếu có PRO hoặc chuyển nơi host.

| File trên Space | Nguồn |
|---|---|
| `README.md` (cấu hình Space: `sdk: gradio`, `sdk_version: 6.34.0`, `python_version: 3.11`) | `space/README.md` |
| `requirements.txt` (chỉ thư viện lúc chạy; `torch` bản CPU) | `space/requirements.txt` |
| `app.py`, `src/{agent,rag,llm,retrieval,vn_text}.py` | Mã nguồn hiện tại |
| `data/chunks.jsonl` (2,7 MB), `data/metadata.json`, `data/cache/emb_dev_vn-emb.npy` (2,7 MB) | Dữ liệu đã xử lý |

- Token BM25 được tách lại lúc khởi động, nên không đưa file pickle lên Space.
- Key **không** nằm trong gói. Bạn tự đặt `GEMINI_API_KEY` và `GROQ_API_KEY` trong Settings → Variables and secrets của Space.
- Lệnh upload liệt kê từng file (`--include`), nên `.env` không thể bị đẩy lên nhầm.
- Gradio 6.34.0 là bản mới nhất trên PyPI hôm nay, thoả yêu cầu ≥ 6.15.0 (vá CVE-2026-48545) trong kế hoạch.

Các bước deploy, **chỉ chạy khi bạn đồng ý** (thay `USER` bằng tên tài khoản Hugging Face của bạn):

```powershell
.venv\Scripts\hf auth login
```

```powershell
.venv\Scripts\hf repos create USER/tro-ly-luat-lao-dong --type space --sdk gradio
```

```powershell
.venv\Scripts\hf upload USER/tro-ly-luat-lao-dong space . --repo-type space
```

```powershell
.venv\Scripts\hf upload USER/tro-ly-luat-lao-dong . . --repo-type space --include "app.py" --include "src/agent.py" --include "src/rag.py" --include "src/llm.py" --include "src/retrieval.py" --include "src/vn_text.py" --include "data/chunks.jsonl" --include "data/metadata.json" --include "data/cache/emb_dev_vn-emb.npy"
```

## Thay đổi code

| File | Thay đổi |
|---|---|
| `app.py` | Mới: giao diện Gradio. Không có GPU thì đặt `RERANK_N=0` trước khi import agent |
| `src/agent.py` | `RERANK_N` (biến môi trường, mặc định 20), truyền xuống mọi lượt `search_law`; `answer(..., rerank_n=)`; `get_article` bỏ dòng breadcrumb |
| `src/llm.py` | 429 "per day" → `RateLimited` ngay, không ngủ chờ |
| `src/eval_rag.py` | Cấu hình `V6b-nr`; so sánh bản `-nr` với bản có rerank |
| `tests/test_agent.py` | +3 test: `get_article` ghép chunk, `rerank_n` được truyền xuống retriever, hết quota ngày không thử lại |
| `space/README.md`, `space/requirements.txt` | Mới: cấu hình Gradio Space (chưa dùng được vì cần PRO) |
| `src/build_static.py` | Mới: dựng `static_space/index.html` từ kết quả V6b đã chạy (8 câu chọn tay, không gọi LLM); tự nhúng `demo.mp4` nếu có |
| `static_space/README.md` | Mới: cấu hình Space tĩnh (`sdk: static`) |
| `tests/test_rag.py` | +1 test `test_static_md` (markdown tối thiểu + link trích dẫn). Tổng 26 test pass |
| `docs/kich_ban_video.md` | Mới: kịch bản video 2–3 phút |
| `.claude/launch.json` | Lệnh chạy app local |

Chạy lại:

```
python app.py                                                   # http://127.0.0.1:7860
python src/build_static.py                                      # static_space/index.html
hf upload quocngo/tro-ly-luat-lao-dong static_space . --repo-type space
python src/eval_rag.py --dataset test --configs V5,V6b,V6b-nr
```

## Hạn chế

- **Không có demo trực tiếp:** người xem chỉ thấy 8 câu đã chạy sẵn và video, không tự hỏi được câu mới. Các câu này được chọn tay trong số các câu trả lời đúng, nên đại diện cho lúc hệ thống chạy tốt; tỷ lệ đúng thật nằm ở bảng đo.
- **Latency CPU đo trên máy local giới hạn 2 luồng.** Kết luận "tắt rerank khi không có GPU" vẫn đúng với mọi máy CPU, nhưng số giây cụ thể sẽ khác.
- **Holdout V6b-nr thiếu 3 câu** (h17–h19). Cả ba là câu ngoài phạm vi mà mọi cấu hình khác đều từ chối đúng. Chạy nốt khi quota reset.
- **Quota khi tự chạy app:** khoảng 270 câu/ngày trên Gemini, sau đó chuyển sang Groq và lỗi với câu dài.
- **V6b-nr chọn sai Điều nhiều hơn** (3/39 câu trên test). Câu trả lời vẫn có căn cứ hợp lệ nhưng không phải căn cứ tốt nhất.
- **Lỗi mới phát hiện khi chọn câu mẫu: mức phạt cho tổ chức.**
  - Nghị định 283 ghi khung phạt cho cá nhân; tổ chức bị phạt gấp đôi (Điều 7).
  - t11 trả lời "doanh nghiệp chậm lương bị phạt 40–50 triệu", đúng phải là 80–100 triệu. h09 cũng vậy.
  - Metric hiện tại không bắt được lỗi này: Hit và trích dẫn vẫn đúng Điều, và câu không có đáp số để chấm.
  - Đưa vào phân tích lỗi tuần 6. Hướng sửa có thể là thêm Điều 7 vào ngữ cảnh mỗi khi trích một Điều xử phạt.

## Việc của bạn

- Quay video theo `docs/kich_ban_video.md`, lưu thành `static_space/demo.mp4`. Sau đó chạy `python src/build_static.py` và lệnh upload trong kịch bản để video hiện trên Space.

## Tuần 6

- Phân loại thủ công 15 câu sai của cấu hình tốt nhất (V6b).
- Phân tích kỹ lỗi mức phạt cá nhân/tổ chức (t11, h09) và thử sửa.
- README hoàn chỉnh (3 trace mẫu từ tuần 4, bảng latency CPU/GPU, link Space tĩnh, video), điền số thật vào bullet CV.
