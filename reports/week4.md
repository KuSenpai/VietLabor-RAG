# Báo cáo tuần 4: Agent (V6)

Ngày: 21/12/2026

## Tóm tắt

- **Agent tự viết chạy được end-to-end** (`src/agent.py`, khoảng 300 dòng, không dùng framework):
  - Vòng lặp tool-calling với 4 tool: `search_law`, `get_article`, `check_validity`, `calculate`.
  - Giới hạn `MAX_STEPS = 6`.
  - Kiểm tra trích dẫn bằng code, sửa 1 lần.
  - Chuyển Gemini → Groq khi bị 429/503.
  - Memory ngắn hạn: giữ K lượt gần nhất và tóm tắt các lượt cũ hơn.
  - Ghi trace từng bước.
- **Cấu hình chạy đầu tiên (V6) kém hơn naive RAG:** từ chối nhầm 13% so với 8%.
  - Nguyên nhân là **ngưỡng từ chối theo điểm rerank**. Ngưỡng chọn trên dev chặn nhầm 5 câu có đáp án trên test, trước khi LLM kịp tìm lại.
  - Trên test **không có ngưỡng nào tách được** câu dùng từ khác luật với câu ngoài phạm vi.
- **Bỏ chặn theo ngưỡng (V6b): 0 câu từ chối nhầm** (V5: 3/39). V6b vẫn từ chối đúng 5/5 câu không có căn cứ, Hit 1,00 (V5: 0,90) và số đúng 9/10 (V5: 8/10).
  - V6b được thiết kế sau khi xem lỗi của V6 trên test. Vì vậy mình soạn thêm **bộ holdout 19 câu** sau khi đã chốt V6b và chạy đúng 1 lần. Kết quả được xác nhận: 0/15 từ chối nhầm (V5: 4/15, CI của chênh lệch [−0,47; −0,07]), 9/9 đáp số đúng, 4/4 câu bẫy gần chủ đề bị từ chối đúng.
- **Giá phải trả:** khoảng 2,3 lần token (4.945 so với 2.131 mỗi câu) và 1,64 lượt gọi LLM mỗi câu (V5: 1,07).
- **Các tool giải quyết đúng loại lỗi đã dự đoán ở tuần 3:**
  - Tìm lại bằng thuật ngữ pháp lý: t22, t23.
  - Tách truy vấn con: t27, t31.
  - Tìm số liệu ở văn bản khác rồi `calculate`: t36, đúng 26.550.000 đồng.
  - Lỗi tính sai gấp 10 lần ở d16 không còn.

## Kết quả so với deliverable

| Deliverable (theo `docs/03_lo_trinh_va_cv.md`) | Trạng thái |
|---|---|
| Vòng lặp tool-calling tự viết, 4 tool, `MAX_STEPS`, fallback Gemini → Groq khi 429 | ✅ `src/agent.py`. Fallback thực tế đã kích hoạt 1 lần trên test và chạy đúng sau khi sửa lỗi (xem "Sự cố") |
| Short-term memory (K lượt + tóm tắt) | ✅ `agent.Session` (K = 3). Kiểm tra bằng test với LLM giả và 1 lần chạy thật 2 lượt |
| Từ chối khi rerank score < ngưỡng (chọn trên dev) | ⚠️ Đã làm (V6) nhưng **gây hại trên test**, nên mặc định tắt. Xem "Ngưỡng từ chối" |
| Log trace mỗi câu ra JSONL | ✅ Mỗi bước có kind, tool, input, output rút gọn, token, thời gian. Ghi trong `eval/results/rag_*_V6*.jsonl` và `logs/trace.jsonl` |
| Bảng V6 vs V5 trên test + bootstrap CI | ✅ Bên dưới |
| 3 trace mẫu đưa vào README | ✅ Có trong báo cáo này. README viết ở tuần 6 |

## Agent (`src/agent.py`)

```
câu hỏi ─► [có lịch sử: LLM viết lại thành câu độc lập | không dấu: LLM thêm dấu]
        ─► search_law(câu hỏi)                        ← luôn chạy, kết quả đưa thẳng cho LLM (đỡ 1 lượt gọi)
        ─► [V6: điểm top-1 < -6 → từ chối, không gọi LLM]
        ─► vòng lặp ≤ 6 lượt: LLM gọi tool hoặc trả lời
              └ V6b: muốn từ chối mà chưa tìm thêm lần nào → code yêu cầu tìm lại 1 lần
        ─► kiểm tra trích dẫn: sai → yêu cầu sửa 1 lần → vẫn sai thì gỡ trích dẫn đó + cảnh báo
        ─► cảnh báo nếu trích văn bản hết hiệu lực (field `warnings`, không chèn vào câu trả lời)
```

| Tool | Cài đặt | Số lần agent gọi trên test (V6b, 44 câu) |
|---|---|---|
| `search_law` | `rag.search` (hybrid RRF + rerank top-20), top-5, nhãn có số hiệu, tên Điều, điểm rerank, trạng thái hết hiệu lực; chunk đã xem chỉ in nhãn | 56 (44 lượt đầu + 12 do LLM gọi) |
| `get_article` | Ghép các chunk của một Điều, bỏ dòng trùng | 1 |
| `check_validity` | Trạng thái hiệu lực, ngày hiệu lực, ghi chú, các quan hệ sửa đổi/thay thế từ `metadata.json` | **0** |
| `calculate` | Duyệt cây `ast`: chỉ số và + − × ÷; không dùng `eval` vì chuỗi do LLM sinh | 9 |

- **`check_validity` không được gọi lần nào**, vì nhãn trích đoạn đã ghi "HẾT HIỆU LỰC" từ tuần 3. Tool này chỉ có ích khi cần danh sách văn bản sửa đổi. Test set chưa có câu nào kiểu đó.
- **Fallback:** chỉ chuyển provider khi hết lượt thử vẫn 429/503. Từ lúc chuyển, cả phần còn lại của câu dùng `qwen/qwen3.8-27b` trên Groq (khác model judge). Lý do: Gemini 3 đòi gửi lại `thought_signature` của chính nó, nên không trộn hai provider giữa chừng.
- **Tool lỗi** (tham số sai, biểu thức không hợp lệ) được trả lại cho model dưới dạng "Lỗi: …" để model tự sửa, không làm sập vòng lặp.

## Kết quả end-to-end trên test set (44 câu: 39 có đáp án, 5 không có căn cứ)

| Config | Hit | Có trích dẫn | Trích dẫn hợp lệ | Trích dẫn trúng gold | Từ chối đúng | Từ chối nhầm | Số đúng | p50 / p95 (s) | token/câu | LLM call/câu |
|---|---|---|---|---|---|---|---|---|---|---|
| V5 (naive RAG + rerank) | 0,90 | 0,92 | 0,98 | 0,80 | 5/5 | 3/39 (0,08) | 8/10 | 2,6 / 7,2 | 2.131 | 1,07 |
| V6 (agent + ngưỡng từ chối) | 0,87 | 0,87 | 1,00 | 0,86 | 5/5 | 5/39 (0,13) | 8/10 | 2,7 / 14,9 | 3.135 | 1,11 |
| **V6b** (agent, bắt tìm lại trước khi từ chối) | **1,00** | **1,00** | 1,00 | 0,83 | 5/5 | **0/39** | **9/10** | 4,1 / 14,4 | 4.945 | 1,64 |

Hit của V6/V6b tính trên **mọi chunk agent đã xem**, không chỉ top-5, nên không hoàn toàn cùng thước đo với V5. Latency có cả thời gian chờ thử lại khi Gemini trả 429/503, nên p95 lớn hơn thực tế.

**Chênh lệch so với V5, ghép cặp theo câu, 95% bootstrap CI (2.000 lần lấy mẫu):**

| Metric | n | V6 − V5 | V6b − V5 | V6b: số câu tăng / bằng / giảm |
|---|---|---|---|---|
| Hit | 39 | −0,03 [−0,13; +0,05] | **+0,10 [+0,03; +0,21]** | 4 / 35 / 0 |
| Từ chối nhầm (thấp là tốt) | 39 | +0,05 [0,00; +0,13] | **−0,08 [−0,18; 0,00]** | 0 / 36 / 3 |
| Số đúng | 10 | 0,00 [−0,30; +0,30] | +0,10 [0,00; +0,30] | 1 / 9 / 0 |
| Trích dẫn trúng gold | 34–36 | +0,07 [0,00; +0,14] | +0,03 [−0,03; +0,11] | 5 / 27 / 4 |
| Từ chối đúng | 5 | 0 | 0 | 0 / 5 / 0 |

- Chỉ Hit có CI không chứa 0. Từ chối nhầm và số đúng đổi **3 câu và 1 câu**: đúng hướng nhưng mẫu quá nhỏ để khẳng định.

**Theo loại câu (V5 → V6b):**

| Loại | n | Từ chối nhầm | Số đúng | Ghi chú |
|---|---|---|---|---|
| multi_hop | 5 | 1 → 0 | 0/1 → 0/1 | t31 nay trả lời đúng ý ("vẫn được nghỉ phép năm bình thường") nhưng không nêu con số 12 |
| situation | 8 | 2 → 0 | 1/1 → 1/1 | t22, t23 |
| calculation | 5 | 0 → 0 | 4/5 → 5/5 | t36 |
| single_hop | 18 | 0 → 0 | | |
| no_diacritics | 3 | 0 → 0 | 3/3 → 3/3 | |
| unanswerable | 5 | | | Từ chối đúng 5/5 ở cả hai |

**Dev (20 câu):** cả V5, V6 và V6b đều Hit 1,00, không từ chối nhầm, từ chối đúng 2/2. Dev không phân biệt được các cấu hình, nên mọi kết luận ở trên dựa vào test.

## Kiểm chứng trên bộ holdout (19 câu mới, `eval/holdout.jsonl`)

Bộ này được soạn **sau khi đã chốt V6b** và chỉ chạy **đúng một lần**; không sửa code hay prompt sau khi xem kết quả.
- **15 câu có đáp án:** ưu tiên cách nói đời thường ("đặt cọc", "nằm viện", "tăng ca", "cưới vợ"), 9 câu có đáp số, 3 câu không dấu.
- **4 câu ngoài phạm vi nhưng gần chủ đề**, đã kiểm tra corpus không có đáp án: tỷ lệ kinh phí công đoàn (corpus chỉ có mức phạt chậm đóng), bồi thường tai nạn lao động, tinh giản biên chế, BHYT hộ gia đình.
- Mọi đáp án chuẩn đã đối chiếu với nguyên văn chunk. Không câu nào trùng chủ đề với 64 câu dev/test.

| Config | Hit | Từ chối nhầm | Từ chối đúng | Số đúng | Trích dẫn hợp lệ | p50 / p95 (s) | token/câu | LLM call/câu |
|---|---|---|---|---|---|---|---|---|
| V5 | 0,80 | 4/15 | 4/4 | 7/9 | 1,00 | 2,9 / 7,9 | 2.036 | 1,16 |
| V6 (ngưỡng) | 0,73 | 4/15 | 4/4 | 8/9 | 1,00 | 2,3 / 9,5 | 2.691 | 1,05 |
| **V6b** | **1,00** | **0/15** | 4/4 | **9/9** | 1,00 | 4,0 / 18,3 | 5.309 | 1,84 |

**Chênh lệch V6b − V5** (ghép cặp, 95% bootstrap CI):

| Metric | n | Chênh lệch | CI |
|---|---|---|---|
| Từ chối nhầm | 15 | **−0,27** | **[−0,47; −0,07]** |
| Hit | 15 | +0,20 | [0,00; +0,40] |
| Số đúng | 9 | +0,22 | [0,00; +0,56] |

- **Kết quả test được xác nhận.**
  - V6b không từ chối nhầm câu nào. V5 từ chối nhầm 4 câu: h01 "đặt cọc", h07 tiền phép năm chưa nghỉ, h14 "giữ lương tháng cuối", h15 "tăng ca".
  - Đọc từng câu thì **15/15 câu trả lời của V6b đúng với đáp án chuẩn**.
  - h07 là câu nhiều bước: agent ghép khoản 3 Điều 113 BLLĐ với khoản 3 Điều 67 NĐ 145, rồi gọi `calculate`, ra đúng 2.500.000 đồng.
- **Ngưỡng từ chối (V6) lại chặn nhầm 4 câu có đáp án** (h01, h07, h09, h15). Đây là xác nhận độc lập cho kết luận ở mục trên.
- **Cả ba cấu hình đều từ chối đúng 4/4 câu bẫy gần chủ đề**, kể cả câu kinh phí công đoàn, nơi corpus có nhiều chunk nói về "kinh phí công đoàn" nhưng không có tỷ lệ đóng. V6b chỉ phải nhắc tìm lại 1/4 câu; 3 câu còn lại model tự tìm thêm trước khi từ chối.
- **Lưu ý:**
  - Người soạn (Claude) đã biết điểm yếu của V5 (từ đời thường), nên bộ này cố ý nhiều câu kiểu đó. Nó kiểm chứng V6b có khớp quá với test hay không, nhưng **không đại diện cho phân bố câu hỏi thật**.
  - n vẫn nhỏ: chỉ chênh lệch từ chối nhầm có CI không chứa 0.

## Ngưỡng từ chối: vì sao V6 thất bại

Ngưỡng -6 chọn trên dev, ở khoảng giữa câu có đáp án thấp nhất (-2,81) và 2 câu không có căn cứ (-8,89; -11,43). Điểm top-1 thấp nhất trên test:

| Điểm | Câu | Có đáp án? |
|---|---|---|
| -11,16 | t41 | không |
| -10,26 | t37 | không |
| -9,68 | t40 | không |
| -9,62 | t38 | không |
| **-9,16** | **t23** ("trừ lương đi muộn") | **có** |
| -8,70 | t39 | không |
| -7,69 | t31 | có |
| -7,02 | t27 | có |
| -6,11 | t22 | có |
| -6,02 | t13 | có (gold đã nằm trong top-5) |

- Không ngưỡng nào tách được hai nhóm. Câu hỏi dùng từ đời thường ("trừ lương", "thỏa thuận miệng") nhận điểm thấp giống hệt câu ngoài phạm vi, nhưng lại chính là loại câu agent tìm lại được.
- **Kết luận:** điểm rerank thấp là tín hiệu để **tìm lại**, không phải để **từ chối**. Việc từ chối để LLM quyết định sau khi đã thử. LLM vẫn đúng 5/5 câu không có căn cứ ở cả V5 lẫn V6b.
- **Lời nhắc "tìm lại" của V6b** chỉ kích hoạt ở đúng 5 câu không có căn cứ: model muốn từ chối, bị yêu cầu tìm thêm, rồi vẫn từ chối. Nó tốn thêm 2 lượt gọi mỗi câu. Các câu t22, t23, t27, t31 được sửa vì **model tự tìm lại khi không bị code chặn**, không phải nhờ lời nhắc. Như vậy giá trị của lời nhắc trên test set này chưa được chứng minh. Nó chỉ là lớp bảo hiểm cho trường hợp model từ chối quá sớm.

## Ba trace mẫu (V6b, test set)

**t36: cần số liệu ở văn bản khác, rồi tính.** 4 lượt gọi LLM, 16.316 token, 15,0 giây.

| # | Loại | Tên | Input | Output (rút gọn) |
|---|---|---|---|---|
| 0 | tool | search_law | câu hỏi gốc | `179273:39` (Luật Việc làm, mức hưởng trợ cấp thất nghiệp), … |
| 1 | llm | gemini | | gọi `search_law("mức lương tối thiểu vùng I theo Chính phủ công bố")` |
| 2 | tool | search_law | | `183939:3` NĐ 293/2025, Điều 3 Mức lương tối thiểu |
| 3–4 | llm → tool | calculate | `5 * 5310000` | 26.550.000 |
| 5–6 | llm → tool | calculate | `0.6 * 50000000` | 30.000.000 |
| 7 | llm | gemini | | Kết luận: 30 triệu vượt trần nên chỉ được **26.550.000 đồng/tháng** [179273:39:1, 183939:3:1] |

**t27: câu hai ý, tách thành hai truy vấn con.** 2 lượt gọi LLM, 8.950 token.

| # | Loại | Tên | Input | Output (rút gọn) |
|---|---|---|---|---|
| 0 | tool | search_law | câu hỏi gốc | `139264:46`, `139264:48`, … (trợ cấp thôi việc, chưa trúng) |
| 1 | llm | gemini | | gọi song song 2 truy vấn |
| 2 | tool | search_law | "trợ cấp mất việc làm điều 47 …" | `139264:47`, điểm 8,6 |
| 3 | tool | search_law | "phương án sử dụng lao động điều 44 …" | `139264:44`, điểm 8,7 |
| 4 | llm | gemini | | Nghĩa vụ trước khi cho nghỉ (Điều 42, 44) và trợ cấp mất việc làm (Điều 47) |

**t40: ngoài phạm vi (thuế TNCN), từ chối sau khi đã tìm lại.** 3 lượt gọi LLM, 8.455 token.

| # | Loại | Tên | Input | Output (rút gọn) |
|---|---|---|---|---|
| 0 | tool | search_law | câu hỏi gốc | điểm top-1 -9,68 |
| 1 | llm | gemini | | "Không tìm thấy căn cứ…" |
| 2 | guard | nudge_research | | yêu cầu tìm lại bằng thuật ngữ pháp lý |
| 3–4 | llm → tool | search_law | "thu nhập chịu thuế thu nhập cá nhân tiền ăn giữa ca…" | chỉ ra các chunk đã có, điểm -7,1 |
| 5 | llm | gemini | | "Không tìm thấy căn cứ trong các văn bản được cung cấp." |

## Sự cố trong tuần

- **Fallback sang Groq lỗi HTTP 400 lần đầu chạy thật.** Gemini đặt `extra_content` ở cả cấp message, không chỉ trong `tool_call`, và Groq từ chối trường lạ. Test với LLM giả không bắt được vì message giả không có trường này. Đã sửa và thêm test với message có đủ các trường của Gemini. Cũng cho chuyển provider khi Gemini trả **503** (quá tải) hết lượt thử, vì lần chạy này Gemini trả cả 503 lẫn 429; trước đây 503 làm dừng cả lượt eval.
- **Test vòng lặp đọc nhầm message:** danh sách messages được truyền theo tham chiếu nên đã bị nối thêm sau đó. Đã sửa test (lỗi ở test, không ở code).

## Hạn chế

- **V6b được chỉnh sau khi xem test.** Đã kiểm chứng trên holdout 19 câu soạn sau, nhưng người soạn vẫn là Claude, người đã biết điểm yếu của hệ thống. Câu hỏi do người dùng thật viết mới là phép thử độc lập.
- **Mẫu nhỏ:** gộp test và holdout mới có 9 câu không có căn cứ và 19 câu có đáp số.
- **Chưa đo faithfulness của V6/V6b bằng judge.** Tuần 3 cho thấy judge chấm sai ở mọi phán quyết "không có căn cứ", và quota Groq còn để dành cho fallback.
- **Chi phí token tăng mạnh ở câu nhiều bước:** t36 dùng 16 nghìn token vì mỗi lượt gửi lại toàn bộ lịch sử. Gemini Flash-Lite miễn phí có giới hạn request/ngày mà tài liệu chưa nêu rõ [cần kiểm tra]. Lần chạy này gặp 429 nhiều lần nhưng không bị chặn hẳn.
- **Memory chỉ kiểm tra trên 1 hội thoại thật 2 lượt.** Bộ test không có câu nhiều lượt.

## Quyết định cho tuần 5

| Quyết định | Lý do |
|---|---|
| App dùng **V6b** (`agent.answer`, mặc định `hard_refuse=False`) | Không từ chối nhầm, đúng nhiều số hơn; chậm hơn V5 khoảng 1,5 giây ở p50 |
| Panel "agent đã làm gì" trong Gradio hiển thị thẳng `trace` | Đã có đủ trường: bước, tool, input, output, thời gian |
| Hiển thị `warnings` (văn bản hết hiệu lực, trích dẫn bị gỡ) tách khỏi câu trả lời | Không làm nhiễu câu trả lời và metric số đúng |
| ~~Thêm 15–20 câu test mới~~ ✅ holdout 19 câu, xác nhận V6b | Từ nay holdout đã "dùng" một lần; lần chỉnh tiếp theo cần câu mới nữa, tốt nhất do người dùng viết |
| Bỏ hoặc giữ `check_validity` sau khi có câu hỏi về văn bản sửa đổi | Hiện 0 lần gọi; nhãn trích đoạn đã làm thay việc của nó |
| Đo latency trên HF Space với GPU = không có: rerank trên CPU mất 26,8 giây/câu (tuần 3) | Đây sẽ là nút thắt lớn nhất khi deploy; cân nhắc tắt rerank hoặc rerank top-10 trên Space |

## Thay đổi code

| File | Thay đổi |
|---|---|
| `src/agent.py` | Mới: vòng lặp agent, 4 tool, kiểm tra/sửa trích dẫn, fallback, `Session` (memory), trace |
| `src/llm.py` | `chat(tools=…, tool_choice=…)` trả thêm `message` gốc; `RateLimited` khi hết lượt thử vẫn 429/503; `FALLBACK = qwen/qwen3.8-27b` |
| `src/rag.py` | Tách `rewrite_query` để agent dùng lại |
| `src/eval_rag.py` | Config V6, V6b; metric từng câu (`per_question`), bảng theo loại câu, `compare` (bootstrap CI ghép cặp) |
| `tests/test_agent.py` | Mới, 10 test với LLM/retriever giả: calculate an toàn, vòng lặp tool, chặn theo ngưỡng, bắt tìm lại, `MAX_STEPS`, tool lỗi, sửa/gỡ trích dẫn, fallback, lọc trường Gemini, memory |
| `tests/test_rag.py` | +1 test `compare` |
| `eval/holdout.jsonl` | Mới: 19 câu soạn sau khi chốt V6b (`source: claude_drafted_holdout`); `eval_rag.py --dataset holdout` |
| `.gitignore` | `logs/` (trace có câu hỏi của người dùng) |

Tổng 23 test, đều chạy qua.

## Cách chạy lại

```
python src/agent.py "Làm 11 năm thì được nghỉ phép năm bao nhiêu ngày?"   # in trace, ghi logs/trace.jsonl
python src/eval_rag.py --dataset dev  --configs V5,V6,V6b
python src/eval_rag.py --dataset test --configs V5,V6,V6b
python src/eval_rag.py --dataset holdout --configs V5,V6,V6b   # chỉ chạy lại khi có thay đổi đã chốt
```
