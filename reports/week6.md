# Báo cáo tuần 6: Phân tích lỗi, sửa lỗi mức phạt, README, CV

Ngày: 21/12/2026

## Tóm tắt

- **Đọc tay toàn bộ 83 câu trả lời của V6b** (dev 20, test 44, holdout 19), đối chiếu với nguyên văn Điều luật. Có **8 câu sai hoặc thiếu**; kế hoạch định phân tích 15 câu, nhưng không có đủ 15 câu sai.
- **Loại lỗi lớn nhất là bỏ quy tắc nằm ở một Điều khác** (3/8 câu):
  - Mức phạt trong NĐ 283/2026 là mức cho cá nhân, còn tổ chức bị phạt gấp đôi (khoản 1 Điều 7).
  - V6b trả lời doanh nghiệp chậm lương bị phạt 40–50 triệu; đúng phải là 80–100 triệu.
  - Metric tự động không bắt được lỗi này, vì Hit và trích dẫn vẫn đúng Điều.
- **Đã sửa bằng metadata, không bằng prompt (V6c):**
  - Nhãn của mỗi đoạn Điều 8–53 NĐ 283 ghi rõ "mức cho cá nhân; tổ chức gấp 02 lần" hoặc "mức cho tổ chức", chép đúng danh sách ngoại lệ trong Điều 7.
  - Trên 4 câu kiểm tra **mới** (`eval/fines.jsonl`): đúng **4/4**, kể cả câu bẫy rơi vào khoản ngoại lệ.
  - Trên 3 câu gốc: t11 và h09 đúng, d11 đúng một phần.
- **V6c không làm hỏng gì đo được:**
  - Test: từ chối nhầm 0/39 (V5: 3/39), đáp số đúng 10/11 (V6b: 9/11).
  - Holdout: từ chối nhầm 0/15, đáp số đúng 9/9.
  - Các chênh lệch ±1 câu với V6b là nhiễu giữa các lần chạy: t42 sai ở lần chạy V6c, nhưng 2 lần chạy lại đều đúng.
- **Phát hiện và sửa một lỗi trong tool `get_article`:** hàm bỏ mọi dòng trùng trong một Điều, nên khoản 8 Điều 58 NĐ 283 mất luôn mức phạt.
- **Tài liệu:**
  - README hoàn chỉnh: bảng kết quả, kiến trúc, phân tích lỗi, quyết định kỹ thuật, cách chạy, license.
  - Bullet CV đã điền số thật và bỏ các ý không đúng với dự án.
  - Thêm `.env.example`. Test chạy bằng `pytest` (27 test).

## Kết quả so với deliverable

| Deliverable (theo `docs/03_lo_trinh_va_cv.md`) | Trạng thái |
|---|---|
| Phân loại thủ công 15 câu sai của cấu hình tốt nhất | ⚠️ Đọc hết 83 câu, chỉ có 8 câu sai hoặc thiếu; phân loại đủ 8 câu, cộng các lỗi do metric và nhãn (bên dưới) |
| README có bảng kết quả + error analysis | ✅ `README.md` |
| Video demo | ⏳ Kịch bản `docs/kich_ban_video.md`; chờ bạn quay |
| CV đã thay hết placeholder | ✅ `docs/03_lo_trinh_va_cv.md` mục 2 và mục 4: không còn `[X]` |
| *(Nice-to-have)* LangGraph, Ollama | ❌ Chưa làm |

## Phân tích lỗi của V6b

Cách làm:
- In câu hỏi, đáp án chuẩn, các trích dẫn và câu trả lời của từng câu.
- Đọc từng câu; câu nào đáng ngờ thì mở nguyên văn Điều bằng `get_article` để đối chiếu.
- Chỉ tính là sai khi câu trả lời sai hoặc thiếu so với văn bản, không dựa vào metric.

| Loại lỗi | Câu | Số câu | Nguyên nhân | Trạng thái |
|---|---|---|---|---|
| **Bỏ quy tắc ở Điều khác** | t11, h09, d11 | 3 | Quy tắc gấp đôi nằm ở Điều 7, còn khung phạt ở Điều 23/26/43. Agent không có lý do để tìm Điều 7 | ✅ V6c |
| **Trả lời thiếu ý** | t15, t09, d05 | 3 | t15: hỏi làm ban đêm ngày lễ, chỉ trả lời phần đơn giá ban ngày 300%. t09: thiếu mức 100 triệu cho lĩnh vực đưa người lao động đi nước ngoài. d05: thiếu giới hạn 40 giờ/tháng | Chưa sửa |
| **Đọc sai cấu trúc câu luật** | t43 | 1 | Điểm b khoản 2 Điều 107 có ba vế nối bằng dấu chấm phẩy; model gán "không quá 40 giờ/tháng" vào vế "làm việc theo tuần". Đáp số vẫn đúng nên metric không bắt được | Chưa sửa |
| **Corpus lỗi thời** | t04 | 1 | Bộ luật Lao động trong corpus còn ghi "Chủ tịch UBND cấp huyện"; cấp huyện đã bãi bỏ từ 01/07/2025. Câu trả lời đúng theo văn bản nhưng sai trên thực tế | Chưa sửa: cần văn bản hợp nhất |

**Các vấn đề không phải lỗi của câu trả lời nhưng làm sai số đo:**

| Vấn đề | Câu | Xử lý |
|---|---|---|
| Đáp án chuẩn sai | d11: ghi 12–15%, tối đa 75 triệu, là mức cho cá nhân, trong khi câu hỏi về công ty | Đã sửa thành 24–30%, tối đa 150 triệu. Bản cũ giữ trong `superseded` kèm lý do. **[cần kiểm tra Điều 7 với bản scan chính thức]**: Điều 7 lấy từ bản PDF có lớp chữ; trước đây mới đối chiếu tay trang 16 và 99 |
| Đáp án chuẩn thiếu đáp số nên metric không bắt được lỗi | t11, d11 | Thêm `expected_number` (80.000.000; 150.000.000). Vì vậy số đúng của V5/V6b trên test giờ tính trên 11 câu thay vì 10 |
| Metric số đúng chấm sai | t31: trả lời đúng nhưng không ghi con số 12 | Giữ nguyên, ghi nhận là hạn chế của metric |
| Metric từ chối chấm sai | h18 (V6b-nr): "không tìm thấy quy định cụ thể…" khác câu mẫu nên không được tính là từ chối | Giữ nguyên; V6b-nr từ chối đúng thực tế là 4/4 |
| Trích dẫn trúng gold thấp ở câu trả lời đúng | t01, t07, t17… | Gold chỉ ghi 1–2 Điều; câu trả lời đúng còn trích thêm Điều liên quan. Không phải lỗi |
| Kết quả dao động giữa các lần chạy | t42, t23 | Xem mục "Độ ổn định" |

## Sửa lỗi mức phạt (V6c)

- **`rag.fine_note`, `rag.label`:**
  - Bảng `ORG_LEVEL` chép từ khoản 1 Điều 7: Điều 8, 9, 49 (cả Điều) và các khoản ngoại lệ ở Điều 10, 19, 36, 37, 38, 42, 48, 50, 52, 53.
  - Mỗi đoạn Điều 8–53 NĐ 283 được gắn nhãn tương ứng ngay trong dòng nhãn mà LLM đọc.
- **Prompt hệ thống:** thêm một quy tắc. Nếu nhãn ghi "mức cho cá nhân" mà người vi phạm là công ty thì phải nêu mức cho tổ chức và cách tính.
- **Vì sao sửa bằng nhãn chứ không chỉ bằng prompt:** chỉ có danh sách ngoại lệ mới cho biết khoản nào đã là mức cho tổ chức. Prompt chung kiểu "tổ chức gấp đôi" sẽ nhân đôi nhầm ở các khoản ngoại lệ; câu f03 được soạn để bắt đúng lỗi này.
- **Cả V5 và agent đều dùng `label`**, nên bản sửa áp dụng cho mọi cấu hình.

**Kiểm tra:**

| Bộ câu | V6b | V6c |
|---|---|---|
| t11 (test) | 40–50 triệu ❌ | 80–100 triệu ✅ |
| h09 (holdout) | 10–20 triệu, không nhắc tổ chức ❌ | Nêu cả mức cho cá nhân và cho tổ chức (20–40 triệu) ✅ |
| d11 (dev) | 12–15%, tối đa 75 triệu ❌ | Áp dụng đúng quy tắc gấp đôi kèm ví dụ, nhưng không nêu mức trần 150 triệu ⚠️ (câu này do Groq trả lời) |
| `eval/fines.jsonl`, 4 câu mới | không chạy được (code V6b đã thay) | **4/4** ✅, gồm f03: khoản 3 Điều 19 là mức cho tổ chức, trả lời 1–3 triệu và không nhân đôi |

- 4 câu fines được soạn **sau khi** phát hiện lỗi, từ những Điều khác với t11, h09 và d11 (Điều 15, 19, 45). Vì vậy đây là phép thử câu chưa thấy, nhưng vẫn do người phát triển soạn.
- Không có số đo V6b trên bộ fines để so sánh, vì code V6b không còn. Bằng chứng cho lỗi trước khi sửa là 3/3 câu gốc đều sai.

## Kết quả V6c

| Cấu hình | Hit | Trích dẫn trúng gold | Từ chối nhầm | Từ chối đúng | Đáp số đúng | token/câu | LLM call/câu |
|---|---|---|---|---|---|---|---|
| **Test (44 câu)** | | | | | | | |
| V5 | 0,90 | 0,80 | 3/39 | 5/5 | 8/11 | 2.131 | 1,07 |
| V6b | 1,00 | 0,83 | 0/39 | 5/5 | 9/11 | 4.945 | 1,64 |
| V6c | 0,97 | 0,82 | 0/39 | 5/5 | **10/11** | 5.006 | 1,64 |
| **Holdout (19 câu)** | | | | | | | |
| V5 | 0,80 | 0,78 | 4/15 | 4/4 | 7/9 | 2.036 | 1,16 |
| V6b | 1,00 | 0,84 | 0/15 | 4/4 | 9/9 | 5.309 | 1,84 |
| V6c | 1,00 | 0,75 | 0/15 | 4/4 | 9/9 | 5.476 | 1,84 |

| V6c so với | Bộ | Metric | Chênh lệch | 95% CI | tăng/bằng/giảm |
|---|---|---|---|---|---|
| V5 | holdout | Từ chối nhầm | −0,27 | [−0,47; −0,07] | 0/11/4 |
| V5 | test | Từ chối nhầm | −0,08 | [−0,18; 0,00] | 0/36/3 |
| V5 | test | Hit | +0,08 | [0,00; +0,18] | 3/36/0 |
| V5 | test | Đáp số đúng | +0,18 | [−0,18; +0,55] | 3/7/1 |
| V6b | test | Đáp số đúng | +0,09 | [−0,18; +0,36] | 2/8/1 |
| V6b | holdout | Trích dẫn trúng gold | −0,09 | [−0,20; −0,01] | 1/9/5 |

- **Gộp test và holdout, V6c so với V5:** từ chối nhầm giảm từ 7/54 xuống 0/54, đáp số đúng tăng từ 15/20 lên 19/20, từ chối đúng vẫn 9/9.
- **Trích dẫn trúng gold của V6c giảm trên holdout** (CI không chứa 0):
  - Nhãn mức phạt khiến model hay nhắc thêm chế tài. Ví dụ h01 trích thêm khoản 2 Điều 15 NĐ 283 (mức phạt khi buộc đặt cọc), h03 trích thêm Điều 7 NĐ 145.
  - Các trích dẫn này hợp lệ và đúng nội dung, nhưng không nằm trong gold.
  - Câu trả lời dài hơn một chút, không sai hơn. Nếu muốn câu trả lời gọn hơn, có thể chỉ gắn nhãn khi câu hỏi nhắc tới phạt.
- **Dev của V6c không dùng để so sánh:** 16/20 câu do Groq trả lời, vì lần chạy đầu rơi đúng lúc Gemini hết quota ngày.

## Độ ổn định giữa các lần chạy

- **t42** ("nghi phep nam duoc may ngay neu lam o cty 11 nam"):
  - Ở lần chạy V6c, câu trả lời chỉ nêu quy tắc thâm niên mà không tính ra 14 ngày.
  - Chạy lại 2 lần với cùng code: **cả 2 lần đúng 14 ngày**.
  - Câu này không liên quan tới NĐ 283, nên đây là dao động của model, không phải hậu quả của bản sửa.
- **t23:** ở lần chạy V6c, agent không đọc tới Điều 127 (cấm phạt tiền thay kỷ luật). Kết luận vẫn đúng, nhưng dựa trên Điều 102 (khấu trừ lương).
- **Hệ quả:** với `temperature = 0`, Gemini vẫn không hoàn toàn tất định. Chênh lệch 1 câu giữa hai cấu hình trên bộ 44 câu không nói lên điều gì; chỉ những chênh lệch có CI không chứa 0, hoặc lỗi có cơ chế rõ như Điều 7, mới đáng tin.

## Latency

- **Lần chạy V6c có p50/p95 là 13,9 / 27,6 s trên test**, so với 4,1 / 14,4 s của V6b.
  - Toàn bộ phần tăng nằm ở bước tìm kiếm: mỗi lượt `search_law` mất 8–12 s, so với 1–1,4 s ở V6b. Thời gian LLM gần như không đổi (p50 3,2 s so với 2,4 s).
  - Lúc chạy, `nvidia-smi` cho thấy GPU 4 GB đang ở mức 98%, dùng chung với các ứng dụng desktop khác, trong đó có MuMuPlayer.
  - Code V6c chỉ thêm chữ vào nhãn, không thêm phép tính. Kết luận: **không so sánh latency của lần chạy này**; số latency đại diện vẫn là của V6b.
- Đây cũng là rủi ro khi demo trên laptop: rerank trên GPU dùng chung có thể chậm gấp 8–10 lần. Nên tắt các ứng dụng dùng GPU trước khi quay video.

## Lỗi trong `get_article`

- **Lỗi:** để bỏ dòng mở đầu khoản mà các chunk điểm lặp lại, hàm dùng `dict.fromkeys` trên **mọi** dòng của Điều. Hệ quả là dòng lặp hợp lệ như "a) Phạt cảnh cáo;" ở các khoản 2–8 Điều 58 NĐ 283 bị xoá, và khoản 8 mất luôn mức phạt 75 triệu.
- **Phát hiện khi:** đối chiếu câu t09. Câu trả lời của V6b vẫn đúng, vì nó đọc chunk qua `search_law` chứ không qua `get_article`.
- **Sửa:** chỉ bỏ dòng đầu của chunk khi nó trùng dòng đầu của chunk liền trước. Test `test_get_article_joins_chunks` giờ có cả trường hợp dòng lặp hợp lệ.
- **Phạm vi ảnh hưởng:** tool `get_article` (agent gọi 1 lần trên test, ở t42), khối nguyên văn trong app Gradio và trên trang tĩnh. Dựng lại trang tĩnh thì 8 câu mẫu không có Điều nào bị đổi nội dung.

## README và CV

- **`README.md`:** viết theo cấu trúc ở mục 3 của `docs/03`, gồm:
  - Demo và câu hỏi nên thử; vấn đề.
  - Kết quả chính: bảng Zalo V0–V5 và bảng end-to-end V4–V6c.
  - Kiến trúc (Mermaid); xử lý tiếng Việt; cách đánh giá.
  - Phân tích lỗi; quyết định kỹ thuật; hạn chế; cách chạy; dữ liệu và license; disclaimer.
- **Bullet CV (`docs/03` mục 2):** đã điền số thật. Đã bỏ hoặc sửa 4 ý không đúng với dự án:
  - "faithfulness tăng X%": faithfulness đã ≈ 1,0 và judge không đáng tin.
  - "human agreement": nhãn đối chiếu do Claude chấm, không phải người.
  - "Qdrant": dự án dùng numpy.
  - "deployed on free CPU with Gradio": Gradio Space cần gói PRO.
- **Mục 4 (câu hỏi phỏng vấn):** đã điền số cho câu về judge, câu về từ chối và câu về đánh đổi agent/RAG.
- **Con số chính trong CV:**
  - MRR@10 0,666 → 0,841 (Zalo).
  - Từ chối nhầm 7/54 → 0/54; đáp số đúng 15/20 → 19/20; từ chối đúng 9/9; khoảng 2,4 lần token.
  - 87 câu đánh giá, 10 biến thể pipeline.
  - Rerank trên CPU 37 s mỗi lượt tìm → khoảng 0,5 s khi tắt rerank.

## Thay đổi code và dữ liệu

| File | Thay đổi |
|---|---|
| `src/rag.py` | `ORG_LEVEL`, `fine_note()`; `label()` gắn nhãn mức phạt; thêm 1 quy tắc vào `SYSTEM` |
| `src/agent.py` | `get_article` chỉ bỏ dòng mở đầu khoản bị lặp, giữ dòng lặp hợp lệ |
| `src/eval_rag.py` | Bộ `fines`; so sánh V6c với V6b |
| `src/build_static.py` | Cập nhật mục "Hạn chế đã biết" |
| `eval/fines.jsonl` | Mới: 4 câu mức phạt công ty (`source: claude_drafted_fines`) |
| `eval/dev_set.jsonl` | d11: sửa đáp án chuẩn, thêm `expected_number` 150.000.000 |
| `eval/testset.jsonl` | t11: thêm `expected_number` 80.000.000 |
| `eval/holdout.jsonl` | h09: bổ sung mức phạt cho tổ chức vào đáp án chuẩn |
| `tests/test_rag.py`, `tests/test_agent.py` | +1 test `fine_note`; mở rộng test `get_article`. Tổng **27 test**, chạy bằng `python -m pytest tests` |
| `README.md`, `.env.example` | Mới |
| `requirements.txt` | Thêm `gradio==6.34.0`, `pytest==9.2.0` |
| `docs/03_lo_trinh_va_cv.md` | Bullet CV và câu trả lời phỏng vấn đã điền số |
| `static_space/index.html` | Đã dựng lại trên máy, **chưa upload** lên Space |

Chạy lại:

```
python -m pytest tests
python src/eval_rag.py --dataset fines --configs V6c
python src/eval_rag.py --dataset test --configs V5,V6b,V6c
```

## Hạn chế

- **Bộ đánh giá vẫn do người phát triển soạn** (có Claude hỗ trợ), kể cả holdout và fines. Người soạn đã biết điểm yếu của hệ thống, nên kết quả có thể lạc quan hơn so với câu hỏi thật.
- **Điều 7 NĐ 283 chưa được đối chiếu với bản scan.** Toàn bộ bản sửa V6c dựa trên danh sách ngoại lệ đọc từ bản PDF có lớp chữ **[cần kiểm tra]**.
- **Ba loại lỗi chưa sửa:** trả lời thiếu ý, đọc sai cấu trúc câu luật, corpus lỗi thời. Hai loại đầu khó sửa bằng code; loại thứ ba cần thêm văn bản hợp nhất.
- **Một lần chạy cho mỗi cấu hình:** kết quả dao động ±1 câu giữa các lần chạy (t42), nên các chênh lệch nhỏ không có ý nghĩa.

## Việc của bạn

- **Duyệt bộ câu hỏi**, nhất là `eval/holdout.jsonl` và `eval/fines.jsonl`, cùng đáp án chuẩn đã sửa của d11.
- **Quay video** theo `docs/kich_ban_video.md`. Tắt các ứng dụng dùng GPU (như MuMuPlayer) trước khi quay.
- **Đối chiếu khoản 1 Điều 7 NĐ 283/2026 với bản scan chính thức** (`data/raw/pdf/`), để xác nhận danh sách ngoại lệ.
