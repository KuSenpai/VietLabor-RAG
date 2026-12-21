# Báo cáo tuần 7: Sửa các lỗi còn lại, đưa lên GitHub

Ngày: 21/12/2026

## Tóm tắt

- **Repo GitHub công khai:** https://github.com/KuSenpai/tro-ly-luat-lao-dong. `docs/03_lo_trinh_va_cv.md` (bullet CV, chuẩn bị phỏng vấn) giữ riêng, không nằm trong lịch sử commit. README có thêm mục ba trace mẫu.
- **Đọc lại 5 câu còn sai của tuần 6, tìm nguyên nhân gốc.** Kết quả:
  - 2 câu đã sửa: t04 sửa được hoàn toàn, t15 sửa được một phần.
  - 2 câu là giới hạn của model sinh câu trả lời: t09, t43.
  - 1 câu không phải lỗi: d05.
- **Lỗi lớn nhất nằm ở bước nạp dữ liệu, không phải ở agent:**
  - Công thức trong HTML nguồn là ảnh PNG, bị bỏ mất khi nạp dữ liệu.
  - Đáp án chuẩn của t15 cũng sai theo (300% thay vì 390%).
  - Bước nạp dữ liệu giờ chép tay 3 công thức từ ảnh, và đánh dấu 3 công thức bị thiếu hẳn trong nguồn.
- **V6d là cấu hình tốt nhất đến nay**, không làm hỏng câu nào trên đủ 67 câu (test 44, holdout 19, fines 4):
  - Test: Hit **39/39**, từ chối nhầm 0/39, đáp số đúng **11/12** (V6c: 38/39 và 10/12).
  - Holdout và fines giữ nguyên: 9/9 và 4/4 đáp số đúng.
  - Hai câu đổi kết quả so với V6c là t23 và t42, cả hai đều tốt lên; đây có thể là dao động giữa các lần chạy (xem bên dưới).
- **Hai lỗi hạ tầng đã sửa:**
  - Cache index nhận ra khi nội dung corpus đổi.
  - `llm.chat` thử lại khi mạng rớt.
- Tổng cộng **30 test**, đều pass.

## Năm câu còn sai

| Câu | Nguyên nhân gốc | Đã sửa | Kết quả V6d |
|---|---|---|---|
| t15: thợ khoán làm ban đêm ngày lễ | Công thức ở khoản 2 Điều 57 NĐ 145 là ảnh, bị bỏ khi nạp dữ liệu. Câu hỏi được sinh tự động từ đoạn đã mất công thức, nên đáp án chuẩn chỉ ghi 300% (đơn giá ban ngày ngày lễ) | Chép tay công thức. Sửa đáp án chuẩn thành 390% = 300% + 30% + 20% x 300%; bản cũ giữ trong `superseded` | ⚠️ Nêu đủ 3 thành phần nhưng chưa cộng ra 390% |
| t04: đình công sai thủ tục | Corpus ghi "Chủ tịch UBND cấp huyện"; cấp huyện đã bãi bỏ từ 01/07/2025 | Nhãn của 12 Điều nhắc cấp huyện ghi chú "đã bãi bỏ". Điều 211 ghi thêm: từ 01/07/2025 đến hết 28/02/2027, Chủ tịch UBND cấp xã nơi doanh nghiệp đặt trụ sở chính chủ trì (Điều 70 NĐ 129/2025/NĐ-CP) | ✅ Câu trả lời nêu cấp xã |
| t09: thẩm quyền phạt của Cục trưởng Công an | Điểm b khoản 8 Điều 58 NĐ 283 có hai mức (75 triệu và 100 triệu); model chỉ nêu mức đầu | Thử thêm quy tắc "nêu đủ các mức trong một điểm": không có tác dụng (2 lần chạy), đã bỏ | ❌ |
| t43: làm thêm tối đa mỗi tháng | Model gán "không quá 40 giờ/tháng" vào vế "trường hợp làm việc theo tuần" | Thử quy tắc "vế sau dấu chấm phẩy là quy định riêng": không có tác dụng (3 lần chạy), đã bỏ. Chạy cùng câu bằng Groq qwen: **đọc đúng ngay** | ❌ Giới hạn của Gemini Flash-Lite |
| d05: làm thêm tối đa mỗi năm | Đọc lại: câu hỏi chỉ hỏi theo năm, câu trả lời đủ 200/300 giờ và các trường hợp. Không phải lỗi | – | Phân loại lại |

**Cách sửa t04 và lý do:**
- **Cùng cơ chế với nhãn mức phạt ở tuần 6:** ghi chú gắn vào nhãn đoạn văn, không sửa nội dung luật.
- **Lần chạy đầu, model bỏ qua ghi chú cấp huyện.** Prompt khi đó chỉ có quy tắc cho nhãn mức phạt, nên đã gộp thành một quy tắc chung: "Ghi chú trong ngoặc ở nhãn trích đoạn là thông tin cập nhật về hiệu lực, mức phạt, cơ quan có thẩm quyền: phải áp dụng khi trả lời".
- **Nguồn cho cơ quan thay thế là báo chí** (LuatVietnam), chưa đối chiếu nguyên văn NĐ 129/2025 **[cần kiểm tra]**. vbpl.vn chặn truy cập tự động, không vượt chặn.

**Vì sao bỏ hai quy tắc đọc luật thay vì giữ lại:**
- Hai quy tắc không làm đúng thêm câu nào mà vẫn tốn token ở mọi câu hỏi.
- t43 chạy bằng qwen thì đúng ngay. Lỗi nằm ở năng lực của model nhỏ, không phải do prompt thiếu chỉ dẫn.
- Cách sửa thật là dùng model mạnh hơn cho câu trả lời cuối. Gói miễn phí của Groq qwen giới hạn 7.000 token/phút và cũng hết quota ngày ngay trong hôm nay, nên chưa đổi.

## Công thức bị mất khi nạp dữ liệu

- **3 ảnh công thức** trong HTML NĐ 145, ở Điều 56 (2 ảnh) và Điều 57 (1 ảnh). `ingest.html_to_lines` giờ thay mỗi ảnh bằng công thức chép tay từ chính ảnh đó, khoá theo sha1 của ảnh. Nếu nguồn đổi ảnh, hash không khớp và dòng đó thành "[bị thiếu]" thay vì sai lặng lẽ.
- **3 công thức thiếu hẳn trong nguồn:** khoản 1 Điều 57 NĐ 145; Điều 23 và Điều 24 văn bản 178757 (trợ cấp hằng tháng).
  - Dấu hiệu nhận biết: dòng kết thúc bằng dấu hai chấm, theo ngay sau là "Trong đó:".
  - Chèn dòng "[Công thức có trong văn bản gốc nhưng bị thiếu trong bản số hóa]", để model không tưởng văn bản liền mạch.
  - Không tự điền công thức từ trí nhớ.
- **Thay đổi corpus:** 1.340 → 1.341 chunk. Chunk `152668:57:k2` dài hơn sau khi có công thức nên tách thành `k2.a-b` và `k2.c`. Bước chấm lại kết quả cũ ánh xạ id cũ sang các chunk con.

## Kết quả V6d

| Bộ câu | Số câu | Hit | Từ chối nhầm | Từ chối đúng | Đáp số đúng |
|---|---|---|---|---|---|
| Test, V5 | 44 | 35/39 | 3/39 | 5/5 | 8/12 |
| Test, V6c | 44 | 38/39 | 0/39 | 5/5 | 10/12 |
| Test, V6d | 44 | **39/39** | 0/39 | 5/5 | **11/12** |
| Holdout, V6c | 19 | 15/15 | 0/15 | 4/4 | 9/9 |
| Holdout, V6d | 19 | 15/15 | 0/15 | 4/4 | 9/9 |
| Fines, V6c | 4 | 4/4 | 0/4 | – | 4/4 |
| Fines, V6d | 4 | 4/4 | 0/4 | – | 4/4 |

- **Đáp số trên test tính trên 12 câu thay vì 11**, vì t15 giờ có đáp số chuẩn 390%. Mọi cấu hình đều sai t15, nên các con số cũ (V5 8/11, V6c 10/11) thành 8/12 và 10/12. Bảng trong README đã tính lại cho mọi cấu hình.
- **Hai câu đổi kết quả so với V6c, đều tốt lên:**
  - t23: V6d tìm được Điều 127 (cấm phạt tiền thay kỷ luật), V6c thì không.
  - t42: V6d tính ra 14 ngày phép; V6c chỉ nêu quy tắc. Tuần 6 đã chạy lại t42 hai lần với code V6c và cả hai lần đều đúng, nên đây là dao động, không phải tác dụng của bản sửa.
  - Kết luận thận trọng: V6d **không tệ hơn** V6c; phần tốt lên đo được thực sự là t04 (đọc tay, metric không chấm cơ quan có thẩm quyền).
- **V6d so với V5 trên test:** Hit +0,10, CI [+0,03; +0,21]; đáp số đúng +0,25, CI [0,00; +0,50]; từ chối nhầm −0,08, CI [−0,18; 0,00].
- **Latency** (GPU không bị ứng dụng khác chiếm):
  - Test: p50/p95 là 6,0 / 14,3 s.
  - Holdout: 5,8 / 22,0 s.
  - Cả hai gần với V6b (4,1 / 14,4 s trên test). Lần chạy V6c (13,9 / 27,6 s) bị GPU dùng chung làm chậm.
- **Chạy nốt test bị dừng 2 lần:** một lần mạng rớt (trước khi có bản sửa thử lại), một lần cả Gemini và Groq báo 429 theo phút. Kết quả lưu theo từng câu nên chỉ cần chạy lại.

## Bộ luật Lao động đã được sửa (phát hiện khi tra t04)

- Theo LuatVietnam (bài ngày 04/12/2026), **Luật 52/2026/QH16** sửa Bộ luật Lao động 2019:
  - Điều 112: ngày lễ tăng từ 11 lên 13 ngày (thêm 27/7 và 24/11).
  - Điều 202, 205: cơ quan nhận thông báo chuyển từ cấp huyện sang cấp xã.
  - Điều 211: Chủ tịch UBND cấp xã "nơi dự kiến hoặc nơi diễn ra đình công" chủ trì.
  - Còn sửa thêm Điều 54, 56, 119, 151 và 214; bãi bỏ Điều 215, 216.
- Trang ghi luật "chưa áp dụng", và không nêu ngày hiệu lực chung; một số quy định nhắc mốc 01/03/2027 **[cần kiểm tra]**.
- **Chưa đưa luật này vào corpus**, vì chưa có hiệu lực và chưa có nguồn văn bản đã ghim. Đã ghi vào mục hạn chế của README. Trước khi luật có hiệu lực cần thêm văn bản và gắn nhãn sửa đổi cho các Điều trên.

## Hạ tầng

- **Cache index (`rag._index`):** trước đây chỉ so số lượng chunk. Nếu nội dung một chunk đổi mà tổng số giữ nguyên, BM25 và embedding vẫn dùng bản cũ mà không báo. Giờ cache so sha1 của toàn bộ nội dung; nội dung khác thì xoá và dựng lại (1.341 chunk mất khoảng 40 s trên GPU).
- **`llm.chat`:** trước đây chỉ thử lại khi gặp lỗi HTTP. Hôm nay eval dừng 2 lần vì `RemoteDisconnected`. Giờ hàm thử lại cả khi mạng rớt hoặc hết thời gian chờ, có test kèm theo.

## Thay đổi code và dữ liệu

| File | Thay đổi |
|---|---|
| `src/ingest.py` | `_FORMULAS` (3 công thức chép tay, khoá theo sha1 ảnh); đánh dấu công thức thiếu |
| `src/rag.py` | `district_note` và `DISTRICT`; nhãn gắn thêm lưu ý cấp huyện; 1 quy tắc chung về ghi chú trong nhãn; cache theo sha1 nội dung |
| `src/llm.py` | Thử lại khi mạng rớt |
| `src/eval_rag.py` | Ánh xạ id chunk cũ sang chunk con khi chấm lại |
| `data/chunks.jsonl` | Dựng lại: 1.341 chunk |
| `eval/testset.jsonl` | t15: đáp án 390%, `expected_number` 390. t04: thêm cơ quan thay thế. Bản cũ giữ trong `superseded` |
| `tests/` | +3 test: ảnh công thức, nhãn cấp huyện, mạng rớt. Tổng **30 test** |
| `README.md` | Mục ba trace mẫu; dòng V6d và cột đáp số tính lại trên 12 câu; bảng phân tích lỗi; mục hạn chế (Luật 52/2026, công thức thiếu) |

Chạy lại:

```
python src/ingest.py
python -m pytest tests
python src/eval_rag.py --dataset test --configs V5,V6c,V6d
```

## Việc còn lại

- **Đối chiếu nguyên văn** Điều 70 NĐ 129/2025 và khoản 1 Điều 7 NĐ 283.
- **Ngày hiệu lực của Luật 52/2026/QH16**: khi có văn bản chính thức thì thêm vào corpus.
- **Model sinh câu trả lời:** t09 và t43 cần model mạnh hơn Flash-Lite. Có thể thử Ollama qwen local (nice-to-have từ tuần 6), vì cách này cũng bỏ được phụ thuộc quota.
