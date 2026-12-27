# VietLabor-RAG — Trợ lý tra cứu luật lao động Việt Nam có trích dẫn

**Demo V6e · Bộ chấm V6f · 11 câu mẫu:** https://huggingface.co/spaces/quocngo/VietLabor-RAG
Video demo: xem trên trang Space (đang cập nhật).

Agentic RAG trả lời câu hỏi về Bộ luật Lao động, BHXH, bảo hiểm thất nghiệp và xử phạt. Mỗi ý trong câu trả lời phải dẫn tới Điều/khoản cụ thể, và trích dẫn được kiểm tra bằng code. Toàn bộ chạy với chi phí 0 đồng: model mã nguồn mở chạy local và API gói miễn phí.

Câu hỏi nên thử: *"Công ty bắt tôi đặt cọc 5 triệu mới cho vào làm, có đúng luật không?"*, *"Công ty tôi ở vùng I, lương đóng BHTN bình quân 50 triệu, mỗi tháng tôi được trợ cấp thất nghiệp bao nhiêu?"*, *"nghi phep nam duoc may ngay neu lam o cty 11 nam"*.

> Thông tin tham khảo, không thay thế tư vấn pháp lý.

## Vấn đề

Chatbot tổng quát hay trả lời luật Việt Nam sai theo ba kiểu: dẫn văn bản đã hết hiệu lực, bịa số Điều, và tự nhân sai con số (lương, trợ cấp). Người hỏi lại thường dùng từ đời thường ("bị đuổi việc", "đặt cọc") chứ không dùng thuật ngữ luật ("đơn phương chấm dứt hợp đồng", "biện pháp bảo đảm"). Dự án này đo từng loại lỗi đó và thêm đúng một cơ chế để sửa mỗi loại.

## V6f · Chấm đáp số theo ngữ cảnh

Ứng dụng Gradio và `agent.answer()` mặc định dùng **V6e**. Demo tĩnh và ba trace bên dưới lấy từ lượt chạy đủ 63 câu của V6e.

**Calculation Guard.** Sau khi viết lại câu hỏi, agent nhận diện một số dạng tính tiền, tỷ lệ phần trăm và ngày phép theo thâm niên. Agent yêu cầu mô hình dùng `calculate` cho phép tính cuối và ghi đáp số kèm đơn vị. Bộ kiểm tra đối chiếu đáp số với kết quả phép tính thành công gần nhất, từ chối biểu thức chỉ chứa hằng số và kiểm tra thêm các tổng phần trăm đơn giản trong lời giải. Nếu chưa khớp và còn đủ bước, agent nhắc tính lại một lần trong giới hạn 6 bước. Sau khi sửa trích dẫn, agent kiểm tra lại. Nếu vẫn không xác minh được, ứng dụng trả cảnh báo và không hiển thị đáp số chưa kiểm chứng.

**Kiểm tra thực tế với t15.** Trong lần thử đầu, mô hình nhập `300 + 30 + 20`, khác phép tính nó mô tả. Sau khi bổ sung quy tắc kiểm tra tỷ lệ, [lượt chạy V6e đã lưu](eval/results/v6e_t15_example.json) cho kết quả công cụ ban đầu là `3,9` trong khi câu trả lời dùng phần trăm. Guard yêu cầu tính lại. Công cụ nhận `300 + 30 + 20 * 300 / 100` và trả `390`, khớp đáp án chuẩn **390%**. Đây là lần thử trong quá trình phát triển. Trong [lượt benchmark chính](https://quocngo-vietlabor-rag.static.hf.space/#t15), agent tính ra 390% ngay lần đầu. Câu này đã được dùng để phát triển Guard.

### Chấm lại 63 câu cho mỗi phiên bản

**V6f là phiên bản bộ chấm ngoại tuyến.** Giữ nguyên 126 câu trả lời, trace, nhãn chuẩn và Calculation Guard. Trong 63 câu mỗi bản có 21 câu gắn đáp số. Theo V6f, **V6e đạt 20/21** và **V6d đạt 19/21**. Chênh lệch giữa hai agent là một câu (t15). Cả hai từ chối nhầm 0/54 câu có căn cứ và từ chối đúng 9/9 câu ngoài phạm vi.

Dùng lại kết quả [44 câu test](eval/results/rag_test_V6e.jsonl) và [19 câu holdout](eval/results/rag_holdout_V6e.jsonl) đã sinh bằng mã nguồn tại [b417605](https://github.com/KuSenpai/VietLabor-RAG/commit/b417605c85047f9e9e2e7d6b2b39103696fa273f), có rerank. Chấm lại [test V6d](eval/results/rag_test_V6d.jsonl) và [holdout V6d](eval/results/rag_holdout_V6d.jsonl) đã lưu bằng cùng bộ chấm V6f. Không dùng lượt chạy riêng t15 để thay thế câu trong benchmark.

| Chỉ số | Test V6d | Test V6e | Holdout V6d | Holdout V6e |
|---|---:|---:|---:|---:|
| Hit@5 | 35/39 | 35/39 | 12/15 | 12/15 |
| Hit toàn bộ | 39/39 | 39/39 | 15/15 | 15/15 |
| Từ chối nhầm | 0/39 | 0/39 | 0/15 | 0/15 |
| Từ chối đúng | 5/5 | 5/5 | 4/4 | 4/4 |
| Đáp số đúng theo V6f | 10/12 | 11/12 | 9/9 | 9/9 |
| Token/câu | 5.234 | 5.551 | 5.815 | 5.662 |
| Lượt gọi LLM/câu | 1,68 | 1,73 | 1,89 | 1,84 |
| Thời gian p50 / p95 (giây) | 6,0 / 14,3 | 2,7 / 21,7 | 5,8 / 22,0 | 3,6 / 22,0 |

**Kiểm tra Calculation Guard.** [Script đối chiếu](src/audit_guard.py) áp dụng lại bộ nhận diện trên truy vấn đã viết lại và đọc các sự kiện trong trace. Guard nhận diện 13 câu. Trong đó, 11 câu có đáp án (t15, t32–t36, t42, h04–h07) đều có đáp số đúng theo bộ chấm. Hai câu còn lại (t39, h16) nằm ngoài phạm vi và được từ chối do thiếu căn cứ. Không có sự kiện `calculation_retry` hay `calculation_unverified`. Lượt chạy này chưa đo được tỷ lệ từ chối nhầm khi nhánh chặn thực sự kích hoạt.

**Ba câu trả lời V6e được chấm lại từ sai thành đúng**

| Mẫu trên demo | Bộ chấm V6e đã chọn | Bộ chấm V6f chọn |
|---|---|---|
| [t44](https://quocngo-vietlabor-rag.static.hf.space/#t44) | 1 tháng cộng thêm | Tổng thời gian nghỉ 7 tháng |
| [h08](https://quocngo-vietlabor-rag.static.hf.space/#h08) | 60 ngày để sử dụng quyền nghỉ | 5 ngày được nghỉ |
| [h14](https://quocngo-vietlabor-rag.static.hf.space/#h14) | Không tìm thấy số sau “Do đó” | Thời hạn chính 14 ngày, tách khỏi ngoại lệ 30 ngày |

V6f xét vai trò của số ngày hoặc tháng theo câu hỏi, ưu tiên tổng và kết quả phép tính, đồng thời giữ dữ kiện ở các câu trước khi câu kết không lặp lại con số. Nếu các giá trị khác nhau có cùng mức ưu tiên cao nhất, bộ chấm không chọn đáp số. Việc chọn số diễn ra trước khi so với đáp án chuẩn. Các câu về tiền, khung phạt và tỷ lệ giữ nguyên cách chấm.

**Giới hạn đánh giá.** Ba ví dụ trên đã được dùng để phát triển bộ chấm, gồm hai câu holdout. Điểm tăng từ 17 lên 20 phản ánh thay đổi cách đo trên cùng câu trả lời. Cần dữ liệu mới để đánh giá khả năng khái quát. Cả hai bản vẫn mất điểm ở t31 vì 12 ngày chỉ xuất hiện trong ví dụ. Điểm số chỉ phản ánh đáp số mục tiêu. Chẳng hạn, h13 của V6e tìm đúng Điều nhưng bỏ sót điều kiện đồng ý bằng văn bản trong đáp án tham chiếu.

**Điều kiện chạy.** V6e dùng Gemini cho 62 câu và chuyển sang Groq ở h06. Một số lượt chờ thử lại sau HTTP 429. Hai phiên bản chạy ở thời điểm khác nhau, nên chênh lệch thời gian và chất lượng không thể quy riêng cho Guard. Đây là một lượt chạy trên mỗi câu.

### So sánh hai bộ chấm

28 câu có đáp số trong bốn bộ dữ liệu được gắn `expected_unit`. Với năm câu hỏi về khung phạt, `expected_upper` quy định thêm cận trên. Bộ chấm ưu tiên kết luận, chuẩn hóa số tiền, bỏ mã trích dẫn và xét vế kết quả của phép tính. Câu có nhiều trường hợp có thể chỉ rõ điều kiện cần chấm bằng `expected_condition`. Câu từ chối không được tính là đúng đáp số.

| Agent | Bộ chấm V6e | Bộ chấm V6f | Thay đổi |
|---|---:|---:|---:|
| V6d | 19/21 | 19/21 | 0 |
| V6e | 17/21 | 20/21 | +3 |

Báo cáo V6f cho [test](eval/results/rag_test_metrics_v6f.json) và [holdout](eval/results/rag_holdout_metrics_v6f.json). Báo cáo V6e trước khi chấm lại vẫn có ở [test](eval/results/rag_test_metrics_v6e.json) và [holdout](eval/results/rag_holdout_metrics_v6e.json). Bảng lịch sử bên dưới kiểm tra sự xuất hiện của con số ở bất kỳ vị trí nào trong câu trả lời.

**Giới hạn.** Guard chưa xác minh được việc chọn công thức pháp lý hoặc dữ kiện đầu vào. Nhận diện ý định và trích đáp số dựa trên mẫu tiếng Việt, có thể bỏ sót cách diễn đạt khác, đặc biệt khi có nhiều kết quả cùng đơn vị. Với câu nhiều ý như t35, bộ chấm chỉ kiểm tra đáp số mục tiêu đã gắn nhãn.

## Kết quả V4–V6d theo cách chấm lịch sử

**Retrieval trên Zalo AI Legal Text Retrieval** (788 câu, 61.425 Điều; 95% bootstrap CI):

| Biến thể | Cấu hình | Hit@1 | Hit@10 | MRR@10 |
|---|---|---|---|---|
| V0 | BM25, âm tiết | 0,443 | 0,826 | 0,577 |
| | BM25, cặp âm tiết (bigram) | 0,543 | 0,883 | 0,666 (0,639–0,694) |
| V2 | Vector `bge-m3` gốc | 0,539 | 0,892 | 0,657 |
| V3 | Vector `Vietnamese_Embedding` | 0,718 | 0,939 | 0,803 (0,780–0,826) |
| V4 | Hybrid BM25 + vector (RRF) | 0,689 | **0,958** | 0,786 |
| V5 | Hybrid + rerank top-20 | **0,769** | 0,954 | **0,841** (0,818–0,861) |

- Rerank là bước có giá trị nhất: so với vector đơn thuần, V5 thắng 123 câu, thua 67.
- `Vietnamese_Embedding` có thể đã thấy dữ liệu Zalo khi huấn luyện [cần kiểm tra], nên coi 0,803 là cận trên.

**End-to-end trên test (44 câu) và holdout (19 câu soạn sau khi chốt agent):**

| Cấu hình | Hit@5 | Hit toàn bộ | Từ chối nhầm | Từ chối đúng | Đáp số đúng | token/câu | LLM call/câu |
|---|---|---|---|---|---|---|---|
| V4: RAG một lượt, hybrid | 0,87 / – | 0,87 / – | 3/39 | 5/5 | 7/12 | 2.262 | 1,07 |
| V5: RAG một lượt, + rerank | 0,90 / 0,80 | 0,90 / 0,80 | 3/39 · 4/15 | 5/5 · 4/4 | 8/12 · 7/9 | 2.131 | 1,07 |
| V6: agent + chặn theo ngưỡng điểm | 0,85 / 0,67 | 0,87 / 0,73 | 5/39 · 4/15 | 5/5 · 4/4 | 8/12 · 8/9 | 3.135 | 1,11 |
| V6b: agent, bắt tìm lại trước khi từ chối | 0,90 / 0,80 | 1,00 / 1,00 | 0/39 · 0/15 | 5/5 · 4/4 | 9/12 · 9/9 | 4.945 | 1,64 |
| V6c: V6b + nhãn mức phạt tổ chức (Điều 7) | 0,90 / 0,80 | 0,97 / 1,00 | 0/39 · 0/15 | 5/5 · 4/4 | 10/12 · 9/9 | 5.006 | 1,64 |
| **V6d: V6c + công thức, nhãn cấp huyện** | 0,90 / 0,80 | **1,00 / 1,00** | **0/39 · 0/15** | 5/5 · 4/4 | **11/12 · 9/9** | 5.234 | 1,68 |
| V6b-nr: V6b không rerank (cho máy chỉ có CPU) | 0,87 / 0,80 | 0,92 / 1,00 | 0/39 · 0/15 | 5/5 · 3/4 | 9/12 · 9/9 | 5.813 | 1,77 |

Hai cột Hit ghi theo thứ tự test / holdout và chỉ tính các câu có đáp án. Các cột đếm dùng dấu · để ngăn cách hai bộ. Token và số lượt gọi LLM tính trên test.

- **Hit@5** (`hit@5`) đo tỷ lệ câu có ít nhất một Điều được chấp nhận trong 5 đoạn đầu tiên.
- **Hit toàn bộ** (`hit_all`, trường `hit` khi phân tích từng câu) tính trên tất cả đoạn đã xem cho cùng câu hỏi, kể cả khi agent tìm lại hoặc đọc cả Điều.
- **V6d** tìm đúng Điều trong 5 đoạn đầu ở 35/39 câu test và 12/15 câu holdout. Sau khi tra cứu thêm, kết quả đạt 39/39 và 15/15. Tìm được Điều đúng chưa đảm bảo câu trả lời đúng. Câu t15 vẫn sai đáp số.

Bảng được chấm lại từ câu trả lời đã lưu trong `eval/results/`. Các nhãn V6b, V6c, V6d chỉ những lần chạy ở các phiên bản khác nhau. Mã hiện tại dùng chung logic agent mới nhất cho cả ba nhãn khi sinh câu trả lời mới.

- **Agent so với RAG một lượt (V6d − V5):**
  - Từ chối nhầm: −0,27 trên holdout, CI [−0,47; −0,07]; −0,08 trên test, CI [−0,18; 0,00].
  - Gộp hai bộ: từ chối nhầm giảm từ 7/54 xuống 0/54, đáp số đúng tăng từ 15/21 lên 20/21, từ chối đúng vẫn 9/9.
  - Đổi lại: khoảng 2,4 lần token và 1,6 lượt gọi LLM mỗi câu.
- **Chặn theo ngưỡng điểm rerank (V6) làm kết quả tệ hơn:** ngưỡng chọn trên dev chặn nhầm 5 câu có đáp án trên test. Câu dùng từ đời thường có điểm thấp ngang câu ngoài phạm vi.
- **Bỏ rerank** để chạy trên CPU làm 3 câu test tìm ra Điều liền kề thay vì Điều đúng, nhưng số câu từ chối nhầm và đáp số đúng không đổi.
- **Latency:** V6b p50/p95 là 4,1 / 14,4 s (GPU RTX 3050 4 GB). V6d là 6,0 / 14,3 s. Lần chạy V6c chậm hơn (13,9 / 27,6 s) vì GPU đang bị ứng dụng khác dùng 98%, không phải do code.

## Kiến trúc

```mermaid
flowchart LR
    Q[Câu hỏi] --> RW{Không dấu / có lịch sử?}
    RW -- có --> L0[LLM viết lại câu hỏi]
    RW -- không --> S
    L0 --> S[search_law: BM25 bigram + vector, RRF, rerank top-20]
    S --> A{Agent loop, tối đa 6 bước}
    A -- tool call --> T[search_law · get_article · check_validity · calculate]
    T --> A
    A -- muốn từ chối, mới tìm 1 lần --> N[Nhắc tìm lại bằng từ khác]
    N --> A
    A -- trả lời --> G{Calculation Guard}
    G -- cần tính lại và còn bước --> A
    G -- chuyển sang kiểm tra nguồn --> C{Kiểm tra trích dẫn bằng code}
    C -- sai --> R[Bắt sửa 1 lần, còn sai thì xoá]
    C -- đúng --> F{Kiểm tra lại đáp số}
    R --> F
    F -- đạt hoặc không cần tính --> OUT[Câu trả lời + trích dẫn + trace]
    F -- không khớp --> W[Cảnh báo và từ chối đáp số]
```

- **Agent tự viết** (`src/agent.py`, khoảng 320 dòng, không dùng framework): vòng lặp tool-calling qua API OpenAI-compatible, nên đổi Gemini ↔ Groq chỉ là đổi URL.
- **4 tool**, mỗi tool sinh ra để sửa một loại lỗi đã đo được:
  - `search_law`: tìm lại bằng thuật ngữ luật khi lần đầu không ra.
  - `get_article`: đọc cả Điều khi đoạn đã tìm chỉ có một phần.
  - `check_validity`: trạng thái hiệu lực và văn bản thay thế.
  - `calculate`: phép tính bằng AST, không `eval`, không để LLM tự nhân.
- **Gemini hết lượt** (429/503, hoặc hết quota ngày) thì chuyển sang Groq.
- **Bộ nhớ hội thoại** giữ 3 lượt gần nhất. Nếu tóm tắt thất bại, ứng dụng giữ nguyên lịch sử, trả lời kèm cảnh báo và thử tóm tắt lại ở lượt sau. Câu hỏi tiếp theo được viết lại thành câu độc lập trước khi tìm.
- **Trace:** mỗi bước (tool, LLM, guard) ghi ra JSONL kèm thời gian và token.

## Ba trace mẫu của V6e

Các bảng tóm tắt [nhật ký chạy V6e](eval/results/rag_test_V6e.jsonl) với `gemini-3.5-flash-lite`. Bấm vào tiêu đề từng câu để xem câu trả lời và mở **Agent đã làm gì** trên demo.

### [t36 · Tra mức lương tối thiểu và tính trần trợ cấp](https://quocngo-vietlabor-rag.static.hf.space/#t36)

> Công ty tôi ở vùng I, lương đóng bảo hiểm thất nghiệp bình quân 6 tháng cuối của tôi là 50 triệu. Mỗi tháng tôi được trợ cấp thất nghiệp bao nhiêu?

4 lượt gọi LLM · 4 lượt gọi công cụ · 16.650 token · 27,4 giây

| Bước | Thành phần | Thao tác và kết quả |
|---|---|---|
| 0 | `search_law` | Tìm thấy Điều 39 Luật Việc làm (`179273:39`) về mức hưởng trợ cấp thất nghiệp. |
| 1–2 | Gemini → `search_law` | Tìm “mức lương tối thiểu tháng theo vùng 2025” và nhận được Điều 3 Nghị định 293/2025/NĐ-CP (`183939:3`). |
| 3–4 | Gemini → `calculate` | Tính 60% mức lương bình quân bằng `50000000 * 0.6`, được 30.000.000 đồng. |
| 5–6 | Gemini → `calculate` | Tính mức trần bằng `5 * 5310000`, được 26.550.000 đồng. |
| 7 | Gemini | So sánh hai kết quả và trả lời **26.550.000 đồng/tháng** theo `179273:39:1` và `183939:3`. |

### [t27 · Tra cứu thêm hai Điều trong một truy vấn](https://quocngo-vietlabor-rag.static.hf.space/#t27)

> Công ty tái cơ cấu và định cho tôi nghỉ việc. Trước khi cho nghỉ công ty phải làm gì, và tôi được trợ cấp gì?

2 lượt gọi LLM · 2 lượt gọi công cụ · 8.396 token · 21,0 giây

| Bước | Thành phần | Thao tác và kết quả |
|---|---|---|
| 0 | `search_law` | Tìm được Điều 42, 46 và 48 của Bộ luật Lao động, còn thiếu Điều 44 và 47. |
| 1–2 | Gemini → `search_law` | “phương án sử dụng lao động trợ cấp mất việc làm điều 44 điều 47 Bộ luật Lao động 2019” → `139264:44`, điểm 1,4. |
| 3 | Gemini | Trình bày nghĩa vụ của công ty (Điều 42, 44, 48) và điều kiện hưởng trợ cấp mất việc làm (Điều 47). |

### [t39 · Tìm lại trước khi từ chối câu hỏi về thuế](https://quocngo-vietlabor-rag.static.hf.space/#t39)

> Lương 20 triệu một tháng thì phải đóng thuế thu nhập cá nhân bao nhiêu tiền?

3 lượt gọi LLM · 2 lượt gọi công cụ · 9.267 token · 4,4 giây

| Bước | Thành phần | Thao tác và kết quả |
|---|---|---|
| 0 | `search_law` | Kết quả đứng đầu là `139264:96`, điểm −8,70. |
| 1 | Gemini | Chưa tìm thấy căn cứ để trả lời. |
| 2 | `nudge_research` | Yêu cầu tìm lại bằng truy vấn khác trước khi từ chối. |
| 3–4 | Gemini → `search_law` | Tìm “thuế thu nhập cá nhân biểu thuế lũy tiến từng phần thu nhập tính thuế”. Kết quả đứng đầu là Điều 102 về khấu trừ tiền lương (`139264:102`), điểm −11,0. |
| 5 | Gemini | “Không tìm thấy căn cứ trong các văn bản được cung cấp.” |

## Xử lý tiếng Việt

- **Chuẩn hoá Unicode NFC** và vị trí dấu (`hoà`/`hòa`) trước khi tách token.
- **BM25 theo cặp âm tiết (bigram)** tốt hơn tách từ: trên Zalo Legal MRR@10 0,666 so với 0,593 (pyvi, underthesea), lại không cần thư viện NLP. Vector (`Vietnamese_Embedding`) không cần tách từ.
- **Câu không dấu:** mọi retriever đều hỏng (2/2 câu không dấu ở dev không vào top 10). Từ điển viết tắt không cải thiện gì đo được. Cách sửa là dùng LLM thêm dấu khi dưới 30% âm tiết có dấu.
- **Chunk theo cấu trúc văn bản luật** (Chương → Điều → khoản → điểm), giữ dòng mở đầu khoản khi tách theo điểm. Ví dụ `[139264:35:2:b]` chỉ hợp lệ khi đoạn đã đọc có điểm b thuộc khoản 2 Điều 35. Với khoảng khoản, mọi khoản trong khoảng phải xuất hiện và thứ tự phải tăng. Bộ kiểm tra đối chiếu nhãn trong văn bản, chưa xác minh ý nghĩa của từng nhận định.

## Đánh giá

| Bộ câu | Số câu | Dùng để |
|---|---|---|
| Zalo AI Legal Text Retrieval (test) | 788 câu, 61.425 Điều | So retriever (Hit@k, MRR@10, bootstrap CI) |
| `eval/dev_set.jsonl` | 20 | Chọn cấu hình, soi lỗi |
| `eval/testset.jsonl` | 44 | Kết quả chính: 6 loại câu (single-hop, tình huống, multi-hop, tính toán, không dấu, ngoài phạm vi) |
| `eval/holdout.jsonl` | 19 | Soạn **sau khi** chốt V6b, chạy 1 lần để kiểm tra có khớp quá với test không |
| `eval/fines.jsonl` | 4 | Câu mới về mức phạt công ty, soạn sau khi phát hiện lỗi Điều 7 |

- **Metric chính:** Hit (Điều đúng có trong các đoạn agent đã đọc), trích dẫn trúng gold, từ chối nhầm, từ chối đúng, đáp số đúng, p50/p95 latency, token và số lượt gọi LLM mỗi câu. So sánh theo cặp với **95% bootstrap CI**.
- **Faithfulness bằng LLM-judge không được dùng làm kết quả chính.** Judge (Groq `gpt-oss-120b`) kết luận 5 câu "không có căn cứ" trên test, cả 5 đều là chấm sai. Đối chiếu tay 20 câu thì mọi câu đều có căn cứ, nên mẫu không có câu sai nào và kappa không xác định.
- **Hạn chế của bộ câu:** câu hỏi và đáp án chuẩn do người phát triển soạn (có Claude hỗ trợ), mỗi đáp án đã đối chiếu nguyên văn Điều luật. Chưa có câu hỏi của người dùng thật.

Đánh giá riêng bộ truy xuất trên Zalo bằng `python src/eval_retrieval.py --dataset zalo`. Xem hướng dẫn chấm lại V6d và V6e bên dưới.

## Phân tích lỗi

Đọc tay từng câu trả lời của V6b trên 83 câu (dev, test, holdout), đối chiếu với nguyên văn Điều luật. Có **8 câu sai hoặc thiếu**; kế hoạch dự kiến phân tích 15 câu, nhưng không có đủ 15 câu sai. Đọc lại sau đó, d05 không phải lỗi (câu hỏi chỉ hỏi giới hạn theo năm), nên còn 7 câu.

| Loại lỗi | Câu | Số câu | Đã sửa? |
|---|---|---|---|
| Bỏ quy tắc nằm ở Điều khác: mức phạt trong nghị định là mức cho cá nhân, tổ chức gấp đôi (Điều 7 NĐ 283) | t11, h09, d11 | 3 | ✅ V6c gắn nhãn tự động: t11, h09 đúng; d11 đúng một phần |
| Mất nội dung khi nạp dữ liệu: công thức là ảnh trong HTML nguồn | t15 (đáp án chuẩn cũng sai: 300% thay vì 390%) | 1 | ⚠️ V6d chép tay 3 công thức; câu trả lời nêu đủ 300% + 30% + 20% nhưng chưa cộng ra 390% |
| Văn bản trong corpus đã lỗi thời | t04: "Chủ tịch UBND cấp huyện", cấp đã bãi bỏ từ 01/07/2025 | 1 | ✅ V6d gắn lưu ý vào nhãn, nêu cơ quan thay thế (Điều 70 NĐ 129/2025) |
| Model sinh bỏ sót hoặc đọc sai câu luật | t09 (thiếu mức 100 triệu), t43 (gán "40 giờ/tháng" vào trường hợp làm theo tuần) | 2 | ❌ Thêm quy tắc vào prompt không có tác dụng với Gemini Flash-Lite; qwen đọc đúng t43. Giới hạn của model |

**Ví dụ 1: t11, "Doanh nghiệp chậm trả lương cho từ 301 người thì bị phạt bao nhiêu?"**
- V6b trả lời 40–50 triệu đồng. Con số đúng theo khung phạt, nhưng khoản 1 Điều 7 quy định đây là mức cho cá nhân, doanh nghiệp bị phạt 80–100 triệu.
- Retrieval không sai: quy tắc nằm ở một Điều khác mà agent không có lý do để tìm.
- Cách sửa (V6c): nhãn của mỗi đoạn Điều 8–53 NĐ 283 ghi rõ "mức cho cá nhân; tổ chức gấp 02 lần" hoặc "mức cho tổ chức", theo đúng danh sách ngoại lệ trong Điều 7.
- Kiểm tra trên 4 câu mới (`eval/fines.jsonl`): đúng 4/4, kể cả câu bẫy rơi vào khoản ngoại lệ (đã là mức cho tổ chức, không được nhân đôi).

**Ví dụ 2: t43, "lam them gio toi da bao nhieu gio 1 thang"**
- Đáp số 40 giờ đúng, nên metric chấm là đúng, nhưng lời giải thích gán giới hạn vào sai vế câu.
- Điểm b khoản 2 Điều 107 có ba vế nối bằng dấu chấm phẩy; model đọc vế thứ ba như một phần của vế thứ hai.
- Metric tự động không bắt được lỗi này. Đây là lý do vẫn cần đọc tay.

**Không phải lỗi của câu trả lời nhưng ảnh hưởng tới số đo:**
- **Đáp án chuẩn sai:** d11 thiếu quy tắc gấp đôi. Đã sửa, bản cũ giữ trong `superseded` kèm lý do.
- **Metric chấm sai:**
  - Ở t31, cách chấm cũ tính cả số nêu trong ví dụ mà chưa xét kết luận.
  - h18 (V6b-nr) từ chối bằng câu chữ khác mẫu nên không được tính là từ chối.
- **Kết quả dao động giữa các lần chạy:** t42 sai ở lần chạy V6c (chỉ nêu quy tắc, không tính ra 14 ngày), nhưng 2 lần chạy lại đều đúng. Chênh lệch ±1 câu giữa hai cấu hình là nhiễu.
- **Lỗi trong tool, phát hiện khi phân tích:** `get_article` từng bỏ mọi dòng trùng trong một Điều, nên mất dòng lặp hợp lệ như "a) Phạt cảnh cáo;" ở từng khoản. Đã sửa và thêm test.

## Quyết định kỹ thuật

| Hạng mục | Chọn | Không chọn | Vì sao |
|---|---|---|---|
| LLM sinh câu trả lời | Gemini `gemini-3.5-flash-lite` (dự phòng Groq `qwen/qwen3.8-27b`) | Model có bước suy nghĩ | Nhanh (~1 s), miễn phí; model suy nghĩ mất 47 s mỗi câu |
| Embedding | `AITeamVN/Vietnamese_Embedding` | bge-m3 gốc, Gemini embedding | MRR@10 0,803 so với 0,657 trên Zalo; chạy local |
| Vector DB | Nhân ma trận numpy (tìm chính xác) | Qdrant, FAISS | 1.341 chunk: tìm chính xác mất vài ms, không cần ANN |
| Kết hợp BM25 + vector | RRF (k = 60) | Cộng điểm có trọng số | Hai loại điểm khác thang đo; RRF không cần tinh chỉnh trọng số trên bộ test nhỏ |
| Agent | Tự viết | LangGraph, LlamaIndex | Kiểm soát từng bước (retry, giới hạn bước, trace, đếm token); khoảng 320 dòng |
| Từ chối | Bắt tìm lại 1 lần rồi mới được từ chối | Ngưỡng điểm rerank | Ngưỡng chọn trên dev chặn nhầm 5 câu có đáp án trên test; không ngưỡng nào tách được câu dùng từ đời thường khỏi câu ngoài phạm vi |
| Demo | Trang tĩnh trên HF Spaces + video | Gradio Space | Gradio Space trên CPU Basic cần gói PRO (HF trả 402, 21/12/2026) |

## Hạn chế và hướng phát triển

- **Corpus chỉ có 9 văn bản**, chưa có văn bản hợp nhất. Bộ luật Lao động còn nhắc "UBND cấp huyện" (đã bãi bỏ từ 01/07/2025); app gắn lưu ý vào nhãn của 12 Điều này, nhưng chỉ Điều 211 nêu được cơ quan thay thế.
- **Bộ luật Lao động đã được sửa bằng Luật 52/2026/QH16**: ngày lễ tăng từ 11 lên 13 ngày, Điều 202, 205, 211 chuyển sang cấp xã. Luật này chưa có trong corpus; khi bắt đầu áp dụng (một số quy định từ 01/03/2027 [cần kiểm tra]), câu trả lời về các Điều này sẽ lỗi thời.
- **3 công thức bị thiếu hẳn trong bản số hóa** (khoản 1 Điều 57 NĐ 145; Điều 23, 24 văn bản 178757): đã đánh dấu "bị thiếu" trong đoạn văn để model không tưởng văn bản liền mạch.
- **Quota miễn phí:** Gemini cho 500 request/ngày (khoảng 270 câu). Groq dự phòng từ chối request dài hơn 7.000 token/phút.
- **Rerank trên CPU** mất khoảng 37 s mỗi lượt tìm (2 luồng). Không có GPU thì app tự tắt rerank: Hit toàn bộ trên test của V6b giảm từ 1,00 xuống 0,92, số câu từ chối nhầm không đổi.
- **Hướng tiếp theo:** thêm văn bản hợp nhất và Luật An toàn, vệ sinh lao động; thu thập câu hỏi thật; thử model local (Ollama) để bỏ phụ thuộc quota.

## Chạy local

Dùng Python 3.11 và PowerShell tại thư mục gốc. Gradio tự tắt rerank khi máy không có GPU CUDA. Repo đã có dữ liệu xử lý sẵn gồm 9 văn bản, 725 Điều và 1.341 đoạn.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Điền `GEMINI_API_KEY` và `GROQ_API_KEY` trong `.env` để dùng chatbot. Lần chạy đầu cần mạng để tải model. Ứng dụng tự tạo `data/cache/` và lưu embedding để dùng lại.

```powershell
.\.venv\Scripts\python.exe app.py
```

Mở http://127.0.0.1:7860. Chỉ chạy `.\.venv\Scripts\python.exe src\ingest.py` khi cần tải nguồn và dựng lại dữ liệu.

### Kiểm thử và chấm lại ngoại tuyến

Sau khi cài thư viện, các lệnh sau chạy được khi chưa có API key. Bộ test có 60 ca, bao gồm khởi tạo cache, lỗi tóm tắt, kiểm tra trích dẫn và phân biệt hai chỉ số Hit.

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
.\.venv\Scripts\python.exe src\eval_rag.py --dataset test --configs V6d,V6e --cached-only
.\.venv\Scripts\python.exe src\eval_rag.py --dataset holdout --configs V6d,V6e --cached-only
```

`--cached-only` đọc các tệp JSONL đã lưu và cập nhật tệp tổng hợp `rag_*_metrics_v6f.json`. Nếu thiếu câu hoặc nội dung câu hỏi thay đổi, lệnh báo lỗi. Khi bỏ cờ này, chương trình có thể gọi API để chạy các câu còn thiếu.

Kiểm tra từng câu có Guard, lượt yêu cầu tính lại, đáp số bị chặn và thay đổi so với V6d bằng `python src/audit_guard.py`. Dựng lại demo bằng `python src/build_static.py`.

### Chạy đánh giá V6e với API

Hai lệnh sau chỉ dùng quota cho câu còn thiếu. Muốn chạy mới, hãy sao lưu rồi đổi tên hai tệp `rag_test_V6e.jsonl` và `rag_holdout_V6e.jsonl` trước. Các cấu hình V5 và V6d dùng lại dữ liệu đã lưu. Tệp ví dụ t15 độc lập với bộ chạy đầy đủ.

```powershell
.\.venv\Scripts\python.exe src\eval_rag.py --dataset test --configs V5,V6d,V6e
.\.venv\Scripts\python.exe src\eval_rag.py --dataset holdout --configs V5,V6d,V6e
```

## Dữ liệu và license

- **Văn bản luật:** dataset `th1nhng0/vietnamese-legal-documents` trên Hugging Face (ghim theo commit). Riêng NĐ 283/2026/NĐ-CP chưa có trong dataset, nên lấy từ bản PDF có lớp chữ trên cổng thông tin UBND tỉnh Quảng Nam, kiểm tra sha256 và đối chiếu tay hai trang (16, 99) với bản scan chính thức. Văn bản quy phạm pháp luật không thuộc đối tượng bảo hộ quyền tác giả [cần kiểm tra số điều luật SHTT sau sửa đổi].
- **Zalo AI Legal Text Retrieval 2021:** chỉ dùng để đánh giá, không phân phối lại. License gốc [cần kiểm tra].
- **Model:**
  - `AITeamVN/Vietnamese_Embedding`: license ghi không thống nhất (model card ghi Apache 2.0, trang repo ghi CC-BY-NC-4.0), nên coi là chỉ dùng phi thương mại.
  - `AITeamVN/Vietnamese_Reranker`: Apache 2.0.
- **Báo cáo từng tuần:** `reports/week1.md` … `reports/week7.md`.

## Disclaimer

Đây là dự án học tập. Câu trả lời có thể sai hoặc lỗi thời; hãy kiểm tra văn bản gốc hoặc hỏi luật sư trước khi quyết định.
