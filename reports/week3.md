# Báo cáo tuần 3: Hybrid, rerank, naive RAG end-to-end

Ngày: 17/12/2026

## Tóm tắt

- **Rerank là bước có giá trị nhất.** Trên Zalo Legal, hybrid + rerank top-20 (V5) đạt **MRR@10 0,841** (95% CI 0,818–0,861), so với 0,803 của dense đơn thuần. Lấy top-30 ứng viên thì không tốt hơn top-20. Đánh đổi lớn là trên CPU 2 luồng, rerank mất **26,8 giây/câu**.
- **RRF một mình không cải thiện thứ hạng đầu** (MRR 0,786), nhưng tìm được gold vào top-10 ở nhiều câu hơn (Hit@10 0,958 so với 0,939).
- **Naive RAG chạy end-to-end trên test set 44 câu:**
  - 100% trích dẫn của V4 hợp lệ (V5 là 96%), kiểm tra bằng code.
  - Từ chối đúng cả 5/5 câu không có căn cứ trong corpus.
  - Câu hỏi không dấu được viết lại bằng LLM nên đã tìm ra đúng điều luật.
- **Naive RAG hỏng ở hai chỗ, và cả hai là lý do cần agent ở tuần 4:**
  - **Câu cần hai điều luật:** một lần tìm kiếm chỉ ra được một nửa.
  - **Phép tính:** model tính sai 10 lần trên dev.
- **LLM-judge không phát hiện được lỗi nào thật.** Trên 20 câu chấm đối chiếu, judge và người chấm cùng cho 20/20 câu là có căn cứ. Cả 5 lần judge kết luận "không có căn cứ" trên toàn test set đều là chấm sai. Faithfulness gần như không phải nút thắt; nút thắt là **retrieval** và **tính cập nhật của corpus**.
- **Corpus có văn bản đã hết hiệu lực:** NĐ 12/2022 (xử phạt) đã bị NĐ 283/2026 thay thế từ 10/09/2026, và một số điều còn nhắc "UBND cấp huyện", cấp đã bãi bỏ từ 01/07/2025. **Đã cập nhật NĐ 283/2026 ngày 21/12** (xem mục "Cập nhật corpus"); việc cấp huyện vẫn còn mở.

## Kết quả so với deliverable

| Deliverable (theo `docs/03_lo_trinh_va_cv.md`) | Trạng thái |
|---|---|
| RRF fusion, reranker, latency rerank top-20 so với top-30 trên CPU | ✅ |
| Naive RAG có trích dẫn + kiểm tra trích dẫn bằng code | ✅ `src/rag.py` |
| Bộ test ≥ 60 câu, đủ 6 loại | ✅ 64 câu (dev 20 + test 44). ⚠️ Người dùng chưa duyệt (xem mục "Bộ test") |
| LLM-judge faithfulness/relevance | ✅ `src/eval_judge.py` (Groq `gpt-oss-120b`) |
| Tự chấm tay 20 câu, đo đồng thuận với judge | ✅ Claude chấm thay theo yêu cầu người dùng, đối chiếu từng ý với văn bản (`eval/human_labels.csv`, cột `nguoi_cham = claude`) |
| Bảng V4–V5 (retrieval + faithfulness + citation precision + latency) | ✅ |

## Model và giới hạn đã kiểm chứng (17/12/2026)

Kiểm tra trực tiếp bằng API key của dự án, không lấy từ nguồn thứ ba:

| Model | Kết quả gọi thử | Ghi chú |
|---|---|---|
| `gemini-3.5-flash-lite` | ✅ ~1 s | **Chọn để sinh câu trả lời** |
| `gemini-3.1-flash-lite` | ✅ ~1 s | Dự phòng |
| `gemini-3.7-flash` | ✅ nhưng 47 s | Model có bước suy nghĩ |
| `gemini-3.8-flash`, `gemini-3.5-flash` | 503 "high demand" | Quá tải tạm thời |
| `gemini-2.5-flash` | 404 | "no longer available to new users" |
| Groq `openai/gpt-oss-120b` | ✅ | **Chọn làm judge.** Header trả về `x-ratelimit-limit-requests: 100`, `x-ratelimit-limit-tokens: 8000` |
| Groq `qwen/qwen3.8-27b` | ✅ | Cùng giới hạn 100 request/ngày |

- Tin "Groq giảm giới hạn ngày còn 100 request/model từ 14/12/2026" trong `docs/02` là **đúng**.
- Gemini không trả giới hạn qua header. Thực tế đã gặp 429 sau khoảng 13 request liên tiếp, cộng thêm nhiều lỗi 503 lúc quá tải. Hàm `llm.chat` tự thử lại với backoff. Giới hạn RPM/RPD chính xác vẫn [cần kiểm tra trong AI Studio].

## Retrieval: V4 (hybrid) và V5 (rerank) trên Zalo Legal

Tập 788 câu, 61.425 điều. Cột cuối so mỗi dòng với dòng ngay trên (thắng/hoà/thua).

| Config | Hit@1 | Hit@5 | Hit@10 | MRR@10 (95% CI) | GPU ms/câu | vs dòng trên |
|---|---|---|---|---|---|---|
| `bm25_bigram` | 0,543 | 0,830 | 0,883 | 0,666 (0,639–0,694) | 1 | – |
| `dense_vn-emb` (V3) | 0,717 | 0,911 | 0,939 | 0,803 (0,779–0,825) | 9 | 269/431/88 |
| `hybrid` RRF (V4) | 0,689 | 0,910 | **0,958** | 0,786 (0,761–0,809) | 11 | 104/581/103 |
| `hybrid_rr20` (V5) | **0,769** | **0,933** | 0,954 | **0,841** (0,818–0,861) | 588 | 143/570/75 |
| `hybrid_rr30` | 0,766 | 0,924 | 0,949 | 0,837 (0,814–0,857) | 905 | 0/759/29 |

Diễn giải:
- **V5 so với dense đơn thuần:** thắng 123, hoà 598, thua 67.
- **RRF chia đều trọng số** nên kéo cả kết quả nhiễu của BM25 lên top-1. Bù lại, nó đưa gold vào top-10 ở nhiều câu hơn, và đó chính là thứ reranker cần.
- **Top-30 không hơn top-20:** không thắng câu nào, thua 29 câu, và chậm hơn 54%. Thêm ứng viên thì cũng thêm câu gây nhiễu cho reranker. **Chọn top-20.**
- **Đối chiếu với model card:** card của `Vietnamese_Reranker` báo MRR@10 0,867 trên tập train Zalo, với độ dài 2.304 token. Ở đây chạy trên tập test, cắt 512 token, ra 0,841. Hai con số nhất quán.
- Cột GPU ms/câu không gồm thời gian mã hoá câu hỏi (khoảng 10 ms/câu). Từ tuần này câu hỏi được mã hoá trước hàng loạt, để giải phóng GPU cho reranker.

**Độ trễ rerank trên CPU** (dev, `CUDA_VISIBLE_DEVICES=-1`, `OMP_NUM_THREADS=2`, mô phỏng HF Spaces CPU Basic 2 vCPU):

| | GPU RTX 3050 | CPU 2 luồng |
|---|---|---|
| Rerank top-20 | 0,59 s | **26,8 s** |
| Rerank top-30 | 0,90 s | **58,2 s** |
| Mã hoá câu hỏi | ~10 ms | ~140 ms |

Kết luận: không thể chạy rerank top-20 trên CPU miễn phí cho một app demo. Các phương án sẽ đo ở tuần deploy:
- giảm còn top-10 và cắt passage còn 256 token;
- lượng tử hoá int8;
- tắt rerank trên bản demo, ghi rõ đánh đổi (MRR 0,841 → 0,786 theo bảng trên).

Trên dev (18 câu), mọi config hybrid/rerank đều ra MRR 0,77–0,81, không phân biệt được với nhau, vì dense đã xếp hạng 1 ở 13/18 câu. Dev quá dễ cho retrieval.

## Naive RAG (`src/rag.py`)

Pipeline xử lý một câu hỏi qua các bước:
1. **Viết lại câu hỏi nếu cần.** Nếu dưới 30% âm tiết có dấu, LLM khôi phục dấu và bung từ viết tắt.
2. **Tìm kiếm hybrid RRF**, kết hợp BM25 bigram với Vietnamese_Embedding (model này chạy trên CPU cho câu hỏi).
3. **Rerank top-20** (chỉ V5).
4. **Đưa top-5 chunk cho `gemini-3.5-flash-lite`**, yêu cầu trả lời kèm trích dẫn `[doc_id:điều(:khoản(:điểm))]`.
5. **Kiểm tra trích dẫn bằng code.** Trích dẫn hợp lệ khi Điều nằm trong các chunk đã đưa cho LLM, và khoản (nếu có ghi) có trong Điều đó.

- **Không dùng framework hay SDK:** gọi API bằng `urllib` (`src/llm.py`), vì Gemini và Groq đều có endpoint tương thích OpenAI.
- **Sửa định dạng trích dẫn trên dev:** LLM hay gộp nhiều mã trong một cặp ngoặc (`[a, b]`), ghi khoản dạng khoảng (`41:1–2`) và điểm con (`89:1:d:d1`). Ban đầu bộ kiểm tra đánh các trích dẫn này là không hợp lệ, dù chúng trỏ vào điều khoản có thật. Mình sửa bộ kiểm tra để đọc được các dạng đó, có test kèm theo.
- **Prompt cấm LaTeX**, vì Gemini có xu hướng viết `$4,5$`.

## Kết quả end-to-end trên test set (44 câu; 39 câu có đáp án, 5 câu không có căn cứ)

_Số liệu mục này đo trên corpus 8 văn bản ngày 17/12. Kết quả sau khi thêm NĐ 283/2026 ở mục "Cập nhật corpus"._

| Config | Hit@5 | Có trích dẫn | Trích dẫn hợp lệ | Trích dẫn trúng gold | Từ chối đúng | Từ chối nhầm | Số đúng (n=10) | p50 / p95 | token/câu | LLM call/câu |
|---|---|---|---|---|---|---|---|---|---|---|
| V4 | 0,87 | 0,90 | **1,00** | 0,79 | **1,00** | 0,10 | 0,60 | 2,0 / 9,4 s | 2.099 | 1,07 |
| V5 | **0,90** | 0,92 | 0,96 | 0,78 | **1,00** | **0,08** | **0,80** | 2,8 / 8,2 s | 1.977 | 1,07 |

LLM-judge (Groq `gpt-oss-120b`), chỉ chấm những câu có đáp án và không bị từ chối:

| Config | Câu được chấm | Faithfulness (TB mệnh đề) | Câu trả lời mọi ý có căn cứ | Relevance TB (1–5) |
|---|---|---|---|---|
| V4 | 35 | 0,982 | 0,94 | 5,00 |
| V5 | 36 | 0,954 | 0,92 | 4,75 |

Giải thích các cột:
- **Trích dẫn trúng gold** chỉ là phần chấm được bằng code: trích dẫn thuộc gold hoặc acceptable. Một trích dẫn hợp lệ ngoài gold vẫn có thể đúng; phần đó để judge chấm.
- **Số đúng** nghĩa là `expected_number` xuất hiện trong câu trả lời. Có 10 câu như vậy, gồm câu tính toán và câu có đáp án là một con số.
- **Latency** đã gồm thời gian chờ thử lại khi Gemini báo 503/429. Đây là độ trễ thực tế trên gói miễn phí, không phải độ trễ của model.
- **Không kết luận V4 hơn V5 về faithfulness.** Chênh 0,03 trên khoảng 35 câu, và judge có lỗi rõ ràng (mục dưới).

### Judge chấm sai: cần nhãn người trước khi tin điểm

Soát tay các câu judge chấm dưới 1:

| Câu | Judge nói | Thực tế |
|---|---|---|
| t13 (V5) | faithfulness 0 | Câu trả lời gần như **nguyên văn** khoản 4 Điều 65 NĐ 145, và chunk đó có trong ngữ cảnh. **Judge sai.** |
| t33 (V4, V5) | Số liệu "6 năm", "4 năm" không có căn cứ; đáp số 20.000.000 không có căn cứ | Số liệu lấy từ câu hỏi, đáp số **đúng**. **Judge sai**, dù prompt đã dặn tính cả dữ kiện từ câu hỏi. |
| t34 (V4) | "50.000 đồng", "8 giờ" không có căn cứ | Lấy từ câu hỏi. **Judge sai.** |
| t09 (V5) | "Phạt đến 75 triệu với một số hành vi giả mạo (điểm a khoản 4 Điều 53)" không có căn cứ | Điểm a khoản 4 Điều 53 NĐ 12/2022 có liệt kê "hành vi giả mạo văn bản, tài liệu…" với mức 75 triệu. **Judge sai.** (Bản trước của báo cáo ghi judge đúng; tra lại văn bản thì không phải.) |

Như vậy **cả 5/5** phán quyết "không có căn cứ" đều sai. Faithfulness thật của V4 và V5 trên test set là **1,00** ở mọi câu đã soát. Lỗi chung của judge: coi dữ kiện lấy từ câu hỏi là "không có căn cứ", và bỏ sót nội dung nằm trong các đoạn liệt kê dài.

### Chấm đối chiếu 20 câu (V5, chọn ngẫu nhiên, seed 7)

Người dùng yêu cầu Claude chấm thay và tra với luật thật. **Đây không phải nhãn người**, nên tỷ lệ đồng thuận dưới đây là Claude so với judge, không phải người so với judge. Cách làm:
1. Đối chiếu từng ý trong câu trả lời với nguyên văn điều khoản trong corpus.
2. Tra web xem văn bản còn hiệu lực không (cột `dung_luat_hien_hanh`).

| Chỉ số | Kết quả |
|---|---|
| Faithful (mọi ý có căn cứ) | Claude 20/20, judge 20/20, đồng thuận 1,00. Kappa **không xác định** vì cả hai chỉ dùng một nhãn, nên mẫu này không đo được khả năng bắt lỗi của judge |
| Relevance | Trùng 15/20, lệch ≤ 1 điểm 19/20. Judge chấm cao hơn ở cả 5 câu lệch |
| Đúng với luật hiện hành | 17/20 đúng, **3/20 chưa chắc** vì văn bản đã đổi (t04, t18, t21) |

Các câu judge chấm relevance cao hơn đều là câu trả lời **thiếu ý**, chứ không phải sai:

| Câu | Claude / judge | Vấn đề |
|---|---|---|
| t08 | 2 / 3 | Chỉ nêu 2/4 chế độ BHXH tự nguyện, thiếu trợ cấp thai sản và BH tai nạn lao động. Lỗi retrieval: không lấy được Điều 4 Luật BHXH 2024 |
| t36 | 3 / 5 | Không ra đáp số (đúng là 26.550.000 đ) vì thiếu mức lương tối thiểu vùng; model trung thực nói rõ điều đó |
| t24 | 4 / 5 | Kết luận đúng nhưng thiếu giới hạn 40 giờ/tháng |
| t18 | 4 / 5 | Trình bày trường hợp *tiếp tục* đình công như một trường hợp được đình công |
| t21 | 4 / 5 | 20–25 triệu là mức cho cá nhân; công ty bị phạt gấp đôi (Điều 6 NĐ 12/2022) |

**Ba câu có thể sai với luật hiện hành** (câu trả lời vẫn đúng với văn bản trong corpus):
- **t21:** NĐ 12/2022 đã bị **NĐ 283/2026/NĐ-CP thay thế, hiệu lực từ 10/09/2026** (theo LuatVietnam và Tạp chí Tòa án; Thư viện Pháp luật lại ghi là "sửa đổi", nên [cần kiểm tra toàn văn]). Mức phạt giữ bản chính văn bằng có thể đã khác.
- **t04, t18:** BLLĐ Điều 211 và NĐ 145 Điều 112 giao việc cho "UBND cấp huyện" và "Sở LĐ-TB&XH". Cấp huyện đã bãi bỏ từ 01/07/2025 và Bộ LĐ-TB&XH đã hợp nhất vào Bộ Nội vụ. Tra web chưa tìm được văn bản nào nói rõ cơ quan nào nhận thẩm quyền về đình công [cần kiểm tra NĐ 128/2025 và NĐ 129/2025].

Hệ quả: corpus 8 văn bản được chọn ở tuần 1 cần **cập nhật NĐ 283/2026** (thay NĐ 12/2022). Các câu test lấy gold từ NĐ 12/2022 (t09, t11, d11) cần xem lại đáp án. **Đã làm ngày 21/12**, xem mục tiếp theo. Tool `check_validity` của agent ở tuần 4 có lý do rõ ràng để tồn tại.

Lỗi dữ liệu phát hiện thêm khi soát:
- **Chunk `139264:219:*`** (BLLĐ Điều 219, sửa đổi các luật khác) ghép lẫn nội dung của luật bị sửa, có đánh số riêng (`1a`, `1b`, "Điều kiện hưởng lương hưu"). Nhãn trích dẫn từ chunk này gây khó hiểu.
- **Breadcrumb Luật BHXH 2024:** Điều 114–115 bị gắn vào "Mục 3. Chế độ tử tuất". Có thể parser bỏ sót một tiêu đề Mục [cần kiểm tra].

Một sửa nhỏ: `kappa()` trước đây trả 1,0 khi cả hai bên chỉ dùng một nhãn, dễ gây hiểu lầm là đồng thuận hoàn hảo. Giờ hàm trả `nan` trong trường hợp đó.

## Cập nhật corpus: NĐ 283/2026 (21/12/2026)

**Nguồn văn bản.** Dataset Hugging Face, kể cả commit mới nhất (08/08/2026), không có NĐ 283/2026 và vẫn ghi NĐ 12/2022 "Còn hiệu lực". Vì vậy văn bản được lấy trực tiếp từ cổng thông tin nhà nước:

| File | Nguồn | sha256 | Dùng làm gì |
|---|---|---|---|
| `283-ndcp.signed.pdf` (4,4 MB, 100 trang) | datafiles.chinhphu.vn (Cổng TTĐT Chính phủ) | `b99a15a5…` | Bản chính thức, nhưng **là ảnh scan**, không trích được chữ. Chỉ dùng để đối chiếu |
| `283_2026_ND-CP_qnm.pdf` (0,56 MB, 100 trang) | storage-vnportal.vnpt.vn (cổng UBND tỉnh Quảng Nam) | `1ca76a41…` | Có lớp chữ, dùng để ingest |

- **Kiểm chứng:** đã đối chiếu tay trang 16 (điểm a khoản 2 Điều 15, mức 20–25 triệu) và trang 99 (Điều 66) của hai bản, nội dung khớp.
- **Toàn văn xác nhận:** khoản 4 Điều 66 viết NĐ 12/2022 "hết hiệu lực thi hành kể từ ngày Nghị định này có hiệu lực" (10/09/2026). Đây là **thay thế**, không phải sửa đổi; điểm [cần kiểm tra toàn văn] ở trên đã được giải quyết.
- **Điều 67 (chuyển tiếp):** vi phạm đã kết thúc trước 10/09/2026 vẫn xử theo văn bản cũ. Vì vậy NĐ 12/2022 được **giữ trong corpus**, chỉ đánh dấu hết hiệu lực.

**Thay đổi pipeline:**
- `ingest.py` nhận thêm văn bản khai báo `"pdf"` trong `documents.json`. Code tự tải file, kiểm tra sha256, trích chữ bằng `pypdf` và ghép dòng PDF thành đoạn: mở đoạn mới khi gặp mốc cấu trúc, dòng IN HOA hoặc khi dòng trước ngắn hơn 55 ký tự, vì văn bản căn đều nên dòng cuối đoạn ngắn. Kết quả parse đủ **68/68 điều**, 222 chunk. 1.118 chunk cũ giữ nguyên từng byte.
- NĐ 12/2022 có `status_override` ghi "Hết hiệu lực toàn bộ từ 10/09/2026" kèm căn cứ.
- **Nhãn trích đoạn đưa cho LLM** có thêm số hiệu văn bản và dòng "(HẾT HIỆU LỰC từ …)" khi văn bản hết hiệu lực toàn bộ. Prompt thêm quy tắc: văn bản hết hiệu lực chỉ dùng cho sự việc xảy ra trước ngày đó. Trước đây LLM chỉ thấy `[mã:điều]` nên không thể biết văn bản nào còn hiệu lực.
- **Hai lỗi phát hiện khi làm:**
  - Regex trích dẫn chỉ nhận mã văn bản toàn chữ số, nên trích dẫn văn bản mới sẽ bị bỏ qua mà không báo gì. Đã sửa để nhận mã dạng `283-2026`.
  - Cache token BM25 (`tok_dev_*.pkl`) không kiểm tra số dòng. Khi corpus thêm văn bản, BM25 sẽ không bao giờ tìm thấy chunk mới. Đã sửa để cache tự tách lại khi số dòng lệch.
- **Hạn chế:** ba chunk khoản 5 Điều 58 (danh sách chức danh Công an) dài khoảng 900 âm tiết vì nguồn là một đoạn liền, nên bị cắt ở 512 token khi embed.

**Câu test đổi gold** (đáp án cũ giữ ở trường `superseded`):

| Câu | Gold cũ | Gold mới | Đáp án mới |
|---|---|---|---|
| t09 | NĐ 12 Điều 53 | NĐ 283 Điều 58 | Cục trưởng thuộc Bộ Công an (khoản 8): đến 75 triệu (lao động, BHXH); đến 100 triệu (đi làm việc ở nước ngoài) |
| t11 | NĐ 12 Điều 17 | NĐ 283 Điều 23 | Không đổi: 40–50 triệu (điểm đ khoản 2) |
| d11 | NĐ 12 Điều 39 | NĐ 283 Điều 43 | 12–15% số tiền **chậm đóng** BHXH bắt buộc, tối đa 75 triệu; nộp 0,03%/ngày. Ghi chú [cần kiểm tra] cũ về dẫn chiếu Luật BHXH 2014 không còn: NĐ 283 dẫn chiếu Luật BHXH 2024 |

t21 giữ gold là BLLĐ Điều 17. Mức phạt 20–25 triệu trong NĐ 283 (điểm a khoản 2 Điều 15) không đổi so với NĐ 12.

**Chạy lại end-to-end trên corpus mới** (Gemini có 17 lần trả 429 và đã tự thử lại, nên latency không so được với lần trước):

| Test set (44 câu) | Hit@5 | Trích dẫn hợp lệ | Trích dẫn trúng gold | Từ chối nhầm | Số đúng (n=10) |
|---|---|---|---|---|---|
| V4 trước → sau | 0,87 → 0,87 | 1,00 → 0,99 | 0,79 → 0,78 | 0,10 → 0,08 | 0,60 → 0,70 |
| V5 trước → sau | 0,90 → 0,90 | 0,96 → 0,98 | 0,78 → 0,80 | 0,08 → 0,08 | 0,80 → 0,80 |

- Thay đổi đều trong phạm vi dao động của LLM (temperature 0 vẫn không tất định); không nên đọc là cải thiện.
- **Điều cần kiểm tra là câu trả lời trích văn bản nào.**
  - V5 không còn câu nào trích NĐ 12/2022. t09, t11, t21 (test) và d11 (dev) đều trích NĐ 283, dù retriever vẫn đưa chunk NĐ 12 vào top-5.
  - V4 (không rerank) ở t09 và t11 trích **cả hai** nghị định cạnh nhau, mức tiền giống nhau nên câu trả lời vẫn đúng. Tuy vậy, khi mức phạt hai văn bản khác nhau, kiểu trả lời này sẽ gây nhầm.
- **Retrieval trên dev:** MRR@10 của hybrid giảm từ 0,769 xuống 0,713, vì d11 giờ có hai nghị định gần như trùng nội dung cạnh tranh nhau. V5 (rerank) giữ nguyên 0,806.
- **Judge chưa chạy lại** (quota Groq). Kết quả judge và chấm đối chiếu ở trên là trên corpus cũ. Kết quả cũ lưu ở `eval/results/before_nd283/`.

## Phân tích lỗi (V5, test set)

| Câu | Loại | Lỗi | Nguyên nhân | Hướng sửa |
|---|---|---|---|---|
| t22 | situation | Từ chối nhầm | Người hỏi nói "thỏa thuận miệng", luật viết "bằng lời nói", nên retriever trượt Điều 14 | Agent viết lại câu hỏi sang thuật ngữ pháp lý, tìm nhiều lần |
| t23 | situation | Từ chối nhầm | "Trừ lương đi muộn", luật viết "phạt tiền, cắt lương thay việc xử lý kỷ luật" (Điều 127) | Như trên |
| t31 | multi_hop | Từ chối nhầm | Cần Điều 65 NĐ 145 và Điều 113 BLLĐ; một lần tìm chỉ ra các điều về thai sản | Agent tách câu hỏi thành truy vấn con |
| t36 | calculation | Không ra đáp số | Có Điều 39 Luật Việc làm (trần 5 lần lương tối thiểu vùng) nhưng thiếu NĐ 293/2025. Model **nói rõ là thiếu số liệu, không bịa**, đúng như mong muốn | Agent tìm tiếp "lương tối thiểu vùng I" |
| t08 | single_hop | Thiếu ý | Không lấy được Điều 4 Luật BHXH, nên câu trả lời chỉ nêu 2/4 chế độ | Rerank hoặc tìm nhiều lần |
| t07, t15 | single_hop | Trích dẫn sai cú pháp | `[139264:219:4:e-1a]`, `[152668:57:c]` (thiếu khoản) | Hướng dẫn định dạng chặt hơn |

Trên dev còn một lỗi kiểu khác: **LLM tính sai số học** ở d16 (`40.000 × 150% × 10 = 6.000.000`, đúng phải là 600.000). Lỗi này không sửa bằng prompt; nó là lý do có công cụ `calculate` cho agent.

**Điểm tốt:**
- Khi không tìm được căn cứ, model **từ chối thay vì bịa**: từ chối nhầm 8% và 0% câu không căn cứ bị trả lời.
- Bước viết lại câu hỏi không dấu chạy tốt: d20 (dev) trượt ở mọi config tuần 2, nay tìm ra đúng Điều 40.

## Bộ test (`eval/testset.jsonl`, 44 câu)

| Loại | Số câu | Nguồn |
|---|---|---|
| single_hop | 18 | Gemini sinh từ chunk ngẫu nhiên (seed 42, `src/gen_questions.py`), Claude lọc |
| situation | 8 | Claude soạn, gold tra tay trên chunk |
| multi_hop | 5 | Claude soạn, mỗi câu cần 2 Điều |
| calculation | 5 | Claude soạn, đáp số tính tay từ văn bản (`expected_number`) |
| unanswerable | 5 | Claude soạn: chủ đề ngoài corpus (đất đai, nhà ở, thuế TNCN, học phí), đã kiểm tra không có trong chunk |
| no_diacritics | 3 | Claude soạn |

- **Lọc câu synthetic:** sinh 32 câu, LLM tự loại 2 câu. Trong 30 câu còn lại, loại 3 câu vì chất lượng (#0 không trả lời được từ chunk, #4 gold mơ hồ vì trùng Điều 46 BLLĐ, #18 câu hỏi lặp lại câu trả lời) và 9 câu để cân bằng loại câu (trùng chủ đề hoặc quá hẹp). **Không lọc theo việc retriever có tìm ra câu đó hay không**, để tránh thiên vị.
- ⚠️ **Hạn chế:**
  - **Chưa có người duyệt:** `docs/02` yêu cầu câu tình huống do người tự viết và người lọc câu synthetic. Ở đây Claude làm cả hai (`source: claude_drafted` / `synthetic_filtered`). Người dùng nên duyệt lại, nhất là các đáp án `reference_answer`.
  - **Người soạn biết trước điểm yếu của hệ thống**, nên test set có thể thiên về các câu khó cho naive RAG, như câu nhiều bước hoặc không dấu.
- Đáp án tính toán dựa trên văn bản trong corpus, ví dụ lương tối thiểu vùng I là 5.310.000 đ theo NĐ 293/2025.

## Quyết định cho tuần 4

| Quyết định | Lý do |
|---|---|
| Retriever mặc định là **V5 (hybrid + rerank top-20)** khi có GPU | MRR 0,841 so với 0,803; top-30 không hơn top-20 |
| Agent (V6) cần ba khả năng: **tìm nhiều lần với truy vấn con**, **viết lại sang thuật ngữ pháp lý**, **`calculate`** | 3/4 lỗi chính của naive RAG thuộc các loại này |
| Giữ nguyên prompt chống bịa (từ chối khi thiếu căn cứ) | 0% câu không căn cứ bị trả lời; model không bịa số ở t36 |
| Không dùng điểm judge làm kết quả chính. Nếu giữ thì sửa prompt (dữ kiện từ câu hỏi luôn có căn cứ) và đo lại trên một mẫu **có chủ đích chứa câu sai** để kappa có nghĩa | 5/5 phán quyết "không căn cứ" là sai; mẫu ngẫu nhiên không có câu sai nào |
| ~~Cập nhật corpus NĐ 283/2026~~ ✅ đã làm 21/12. Còn lại: xác định cơ quan thay cấp huyện (t04, t18) | Câu trả lời đúng văn bản nhưng có thể sai luật hiện hành |
| Tool `check_validity` dùng trường hiệu lực trong `metadata.json`; agent nêu rõ khi trích văn bản hết hiệu lực | V4 trích cả hai nghị định cạnh nhau ở t09, t11 |
| Chỉ số chính cho agent: **từ chối nhầm, câu trả lời thiếu ý, số đúng**, chứ không phải faithfulness | Faithfulness đã ≈ 1,0; lỗi thật nằm ở retrieval và tính toán |
| Chấm dev bằng judge vào ngày khác | Quota Groq 100 request/ngày, hôm nay đã dùng 71 |

## Thay đổi code

| File | Thay đổi |
|---|---|
| `src/retrieval.py` | `rrf`, `rerank` (Vietnamese_Reranker, rev `f536976`); `load_model(device=...)` cho phép giữ model embedding trên CPU trong khi reranker dùng GPU (mỗi lúc chỉ 1 model trên GPU) |
| `src/eval_retrieval.py` | Thêm config `hybrid`, `hybrid_rrN`; mã hoá trước toàn bộ câu hỏi |
| `src/llm.py` | Mới: gọi Gemini/Groq qua `urllib`, tự thử lại khi 429/5xx, đọc key từ `.env` |
| `src/rag.py` | Mới: pipeline RAG, viết lại câu hỏi, kiểm tra trích dẫn |
| `src/gen_questions.py`, `src/eval_rag.py`, `src/eval_judge.py` | Mới: sinh câu hỏi, đánh giá end-to-end (tự chạy tiếp chỗ đang dở), judge + độ đồng thuận |
| `src/ingest.py` | Văn bản ngoài dataset từ PDF (`fetch_pdf` kiểm tra sha256, `pdf_to_lines` ghép dòng) |
| `src/rag.py` (21/12) | Nhãn trích đoạn có số hiệu và trạng thái hết hiệu lực; regex trích dẫn nhận mã `283-2026`; cache BM25 tự tách lại khi corpus đổi (cả `eval_retrieval.py`) |
| `tests/` | +6 test (RRF, kiểm tra trích dẫn kể cả mã `283-2026`, phát hiện câu không dấu, trích số, kappa, ghép dòng PDF). Tổng 12 test, đều chạy qua |

**Sự cố tokenizer của reranker:** repo `AITeamVN/Vietnamese_Reranker` chỉ có `sentencepiece.bpe.model`, và transformers 5.27 đọc nhầm nó thành file tiktoken. Giải pháp là dùng tokenizer XLM-R của Vietnamese_Embedding. Đã kiểm tra tokenizer này cho token **giống hệt** file sentencepiece của chính repo reranker trên 300 chunk (gói `sentencepiece` chỉ cài tạm để kiểm tra rồi gỡ).

## Cách chạy lại

```
python src/ingest.py                          # tải lại PDF NĐ 283/2026 nếu chưa có, kiểm tra sha256
python src/eval_retrieval.py --dataset zalo --configs bm25_bigram,dense_vn-emb,hybrid,hybrid_rr20,hybrid_rr30
python src/eval_rag.py --dataset dev --configs V4,V5
python src/eval_rag.py --dataset test --configs V4,V5
python src/eval_judge.py --dataset test --configs V5,V4
python src/eval_judge.py --agreement          # sau khi điền eval/human_labels.csv
```

Cần `.env` có `GEMINI_API_KEY` và `GROQ_API_KEY`.
