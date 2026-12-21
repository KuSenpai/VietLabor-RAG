# Báo cáo tuần 1: Dữ liệu & chunking

Ngày: 13/12/2026

## Kết quả so với deliverable

| Deliverable (theo `docs/03_lo_trinh_va_cv.md`) | Trạng thái |
|---|---|
| `chunks.jsonl` + bảng thống kê | ✅ 8 văn bản, **1.118 chunk** |
| Kiểm tra 30 chunk ngẫu nhiên, tỷ lệ cắt sai < 5% | ✅ **0/30** cắt sai ranh giới (2/30 thiếu tham chiếu chéo, đã sửa) |
| 20 câu dev set | ✅ `eval/dev_set.jsonl`, gold đã đối chiếu nguyên văn |
| Tải Zalo Legal, kiểm tra license & qrels | ✅ định dạng OK; license **[cần kiểm tra]** |

Cách tái lập:

```
python -m venv .venv && .venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python src\ingest.py      # tải (HTTP range) + parse + chunk, ~1 phút lần đầu
.venv\Scripts\python tests\test_ingest.py
.venv\Scripts\python src\zalo.py
```

## Thay đổi so với kế hoạch

1. **Nguồn dữ liệu:** vbpl.vn trả **HTTP 403** cho truy cập tự động (cả trang chủ lẫn robots.txt). Không vượt chặn mà chuyển sang bản crawl vbpl.vn trên Hugging Face: [`th1nhng0/vietnamese-legal-documents`](https://huggingface.co/datasets/th1nhng0/vietnamese-legal-documents) (CC-BY-4.0, 171.556 văn bản, có metadata hiệu lực + 1.033.255 quan hệ giữa văn bản). Ghim commit `8977887f` (bản 08/08/2026) để tái lập được.
   - File nội dung nặng 784 MB nên **chỉ đọc theo vùng (HTTP range)** những row group chứa 8 văn bản cần, không tải cả file.
   - Hệ quả: văn bản ban hành sau 08/2026 không có trong corpus.
2. **Thư viện:** chưa cần `underthesea` ở tuần này (tách từ dùng cho BM25 ở tuần 2). Parse HTML bằng `html.parser` có sẵn, không cài lxml.

## Danh sách văn bản & hiệu lực

| Văn bản | Nội dung | Hiệu lực (sau ghi đè) |
|---|---|---|
| 45/2019/QH14 | Bộ luật Lao động 2019 | Hết hiệu lực một phần |
| 145/2020/NĐ-CP | Điều kiện lao động & quan hệ lao động | Hết hiệu lực một phần |
| 10/2020/TT-BLĐTBXH | Nội dung HĐLĐ, hội đồng thương lượng tập thể | Còn hiệu lực |
| 293/2025/NĐ-CP | Lương tối thiểu vùng (từ 01/01/2026) | Còn hiệu lực |
| 41/2024/QH15 | Luật Bảo hiểm xã hội 2024 | Còn hiệu lực ⚠️ ghi đè |
| 158/2025/NĐ-CP | BHXH bắt buộc | Còn hiệu lực |
| 74/2025/QH15 | Luật Việc làm 2025 (gồm bảo hiểm thất nghiệp) | Còn hiệu lực |
| 12/2022/NĐ-CP | Xử phạt VPHC lĩnh vực lao động, BHXH | Còn hiệu lực |

**Lỗi metadata phát hiện được:** nguồn ghi Luật BHXH 2024 "Hết hiệu lực toàn bộ" từ 01/01/2026, với quan hệ "Thay thế" từ Luật Việc làm 2025. Đọc nguyên văn khoản 2 Điều 54 Luật Việc làm 2025 thì văn bản hết hiệu lực là *"Luật Việc làm số 38/2013/QH13 đã được sửa đổi, bổ sung một số điều theo Luật số 41/2024/QH15"*. Crawler đã gán nhầm số hiệu. Đã ghi đè trong `data/documents.json`, có lưu cả trạng thái gốc (`status_source`) và lý do (`status_note`).
→ Bài học cho tool `check_validity`: **không tin mù quáng metadata hiệu lực**. Câu trả lời nên kèm ngày dữ liệu và nhắc người dùng kiểm tra lại.

## Thống kê chunk

| Văn bản | Điều parse | Điều lớn nhất thấy | Chunk | Âm tiết TB | Max | > 300 |
|---|---|---|---|---|---|---|
| 45/2019/QH14 | 220 | 220 | 259 | 148 | 298 | 0 |
| 145/2020/NĐ-CP | 115 | 115 | 225 | 184 | 486 | 5 |
| 10/2020/TT-BLĐTBXH | 12 | 12 | 25 | 166 | 299 | 0 |
| 293/2025/NĐ-CP | 5 | 5 | 9 | 149 | 263 | 0 |
| 41/2024/QH15 | 141 | 141 | 218 | 179 | 300 | 0 |
| 158/2025/NĐ-CP | 45 | 45 | 125 | 199 | 564 | 3 |
| 74/2025/QH15 | 55 | 55 | 71 | 162 | 286 | 0 |
| 12/2022/NĐ-CP | 64 | 64 | 186 | 207 | 375 | 5 |
| **Tổng** | **657** | | **1.118** | **178** | **564** | **13** |

- Cột "Điều lớn nhất thấy" là phép **tự kiểm tra**: nếu nhỏ hơn số Điều parse được tức là có Điều bị nuốt vào Điều trước.
- 13 chunk vượt 300 âm tiết đều là **một điểm đơn lẻ** đã dài sẵn (tối đa 564 âm tiết, ước khoảng 750 token), vẫn nằm trong giới hạn 2048 token của embedding. Giữ nguyên.
- Tham chiếu chéo: 989 tham chiếu trên 463 chunk; 31 trỏ tới văn bản ngoài corpus (`?:N`).

### Quy tắc chunk (tóm tắt)

1. HTML → dòng theo **thẻ khối** (HTML nguồn đã prettify, nếu tách theo text node thì "một số điều" thành 3 dòng).
2. Chuẩn hoá: NFC + thống nhất vị trí dấu về kiểu cũ (`hoà→hòa`, `thuỷ→thủy`). Corpus dùng lẫn cả hai kiểu: "thỏa" 411 lần, "thoả" 3 lần; "khỏe" 105, "khoẻ" 8.
3. Parse Chương → Mục → Điều. **Điều mới chỉ khi số Điều = Điều trước + 1.**
4. 1 Điều = 1 chunk. Điều > 300 âm tiết thì gom các Khoản liên tiếp. Khoản vẫn quá dài thì tách theo Điểm và **lặp lại dòng dẫn của Khoản** (mức phạt, điều kiện thường nằm ở dòng dẫn).
5. Mỗi chunk có breadcrumb `Văn bản > Chương > Mục > Điều > Khoản, điểm` ở đầu, cùng metadata và danh sách tham chiếu chéo.

## Lỗi gặp ở dữ liệu thật & cách xử lý

| # | Hiện tượng | Ví dụ | Xử lý | Có test |
|---|---|---|---|---|
| 1 | Văn bản trích nguyên văn Điều của luật khác | Điều 219 BLLĐ chứa "Điều 32. Những tranh chấp…" của BLTTDS | Quy tắc số Điều tăng đúng 1 | ✅ |
| 2 | Mẫu biểu trong phụ lục có "Điều 1…10" riêng | NĐ 145/2020 có 43 bảng/mẫu | Dừng ở "Phụ lục" + quy tắc #1 | ✅ |
| 3 | **Lỗi gõ dấu trong nguồn** | Luật BHXH 2024: **"Điêu 38."** → chỉ parse được 37/141 Điều | Regex chấp nhận mọi biến thể dấu của "Điều"; bắt được nhờ phép tự kiểm tra | ✅ |
| 4 | Số khoản đứng riêng 1 dòng | Luật Việc làm: "1." / "Người lao động là…" | Gộp với dòng sau | ✅ |
| 5 | Tiêu đề Chương kéo dài nhiều dòng | "Chương IV. Hành vi vi phạm, … mức xử phạt và" bị cụt | Gom tới heading kế tiếp | ✅ |
| 6 | Khối chữ ký dính vào Điều cuối | "TM. CHÍNH PHỦ / … / Hồ Đức Phớc" | Dừng ở dòng kết thúc "./." và các chức danh người ký | ✅ |
| 7 | Tham chiếu số nhiều viết thường | "các điều 35, 36 và 37 của Bộ luật này" | Regex nhận danh sách số | ✅ |
| 8 | Viết thường hoá tiêu đề IN HOA làm mất hoa tên riêng | "người lao động việt nam" | Danh sách tên riêng nhỏ | – |

## Kiểm tra 30 chunk ngẫu nhiên

Mẫu lấy bằng `random.Random(42).sample(chunks, 30)` trên `chunks.jsonl`. Tiêu chí: (R) ranh giới bắt đầu ở đầu Điều/Khoản và kết thúc trọn câu; (B) breadcrumb đúng Chương/Mục/Điều; (T) tham chiếu chéo trích đủ.

| # | chunk_id | R | B | T | Ghi chú |
|---|---|---|---|---|---|
| 1 | 139264:197:k4 | ✅ | ✅ | ❌→✅ | thiếu "các điều 200, 201 và 202" → đã sửa (#7) |
| 2 | 139264:39 | ✅ | ✅ | ❌→✅ | thiếu "các điều 35, 36 và 37" → đã sửa (#7) |
| 3 | 175027:26 | ✅ | ✅ | ✅ | |
| 4 | 146696:7 | ✅ | ✅ | ✅ | |
| 5 | 152668:103:k2 | ✅ | ✅ | ✅ | |
| 6 | 152668:13 | ✅ | ✅ | ✅ | |
| 7 | 139264:184 | ✅ | ✅ | ✅ | |
| 8 | 153913:63 | ✅ | ✅ | ✅ | |
| 9 | 139264:156 | ✅ | ✅ | ✅ | breadcrumb dài (~60 từ), xem tuần 2 |
| 10 | 179273:3 | ✅ | ✅ | ✅ | |
| 11 | 139264:51 | ✅ | ✅ | ✅ | |
| 12 | 139264:47 | ✅ | ✅ | ✅ | |
| 13 | 139264:169 | ✅ | ✅ | ✅ | |
| 14 | 152668:100:k1 | ✅ | ✅ | ✅ | |
| 15 | 152668:114:k1 | ✅ | ✅ | ✅ | chunk rất ngắn (17 âm tiết), chấp nhận |
| 16 | 153913:33 | ✅ | ✅ | ✅ | |
| 17 | 139264:41:k3 | ✅ | ✅ | ✅ | |
| 18 | 152668:84:k1-2 | ✅ | ✅ | ✅ | |
| 19 | 178757:44 | ✅ | ✅ | ✅ | 2 tham chiếu ngoài corpus (`?`) đúng |
| 20 | 152668:101:k3 | ✅ | ✅ | ✅ | |
| 21 | 179273:45 | ✅ | ✅ | ✅ | |
| 22 | 175027:31:k1.d-đ | ✅ | ✅ | ✅ | tách theo điểm, dòng dẫn được lặp lại đúng |
| 23 | 139264:9 | ✅ | ✅ | ✅ | |
| 24 | 152668:37:k1 | ✅ | ✅ | ✅ | "khoản 2 Điều 63 của Bộ luật Lao động" → `139264:63` đúng |
| 25 | 179273:4 | ✅ | ✅ | ✅ | |
| 26 | 175027:112 | ✅ | ✅ | ✅ | |
| 27 | 152668:29 | ✅ | ✅ | ✅ | |
| 28 | 152668:97:k2 | ✅ | ✅ | ✅ | nội dung nhắc "Sở LĐTBXH", cơ quan đã thay đổi sau 2025 (vấn đề nội dung, không phải chunking) |
| 29 | 175027:106 | ✅ | ✅ | ✅ | |
| 30 | 139264:167 | ✅ | ✅ | ✅ | |

**Kết quả:** ranh giới sai 0/30, breadcrumb sai 0/30, tham chiếu thiếu 2/30 (đã sửa). Đạt ngưỡng < 5%.

## Zalo Legal (benchmark retrieval tuần 2)

Nguồn: [`GreenNode/zalo-ai-legal-text-retrieval-vn`](https://huggingface.co/datasets/GreenNode/zalo-ai-legal-text-retrieval-vn), ghim commit `12d76d4d`.

| | |
|---|---|
| Corpus | 61.425 điều luật (id dạng `100/2019/nđ-cp+5` = số hiệu + số Điều, cùng mức chi tiết với gold của mình) |
| Query test / train | 788 / 2.432 |
| Qrels test | 793 cặp, trung bình 1,01 điều đúng/câu; 0 gold thiếu trong corpus |
| Trùng query giữa train và test | **24 câu**: không ảnh hưởng khi chỉ đánh giá, phải loại nếu sau này fine-tune |
| License | Card ghi **MIT**, nhưng đây là bản đóng gói lại dữ liệu cuộc thi Zalo AI 2021. **[cần kiểm tra]** điều khoản gốc của ban tổ chức → chỉ dùng để đánh giá, không phân phối lại trong repo |
| Lưu ý | Số câu test (788) khác bảng 640 câu eval trong paper NAACL 2025: khác split, phải ghi rõ khi so sánh số liệu với paper |

## Dev set (20 câu)

`eval/dev_set.jsonl`: 7 single-hop, 4 tình huống, 3 multi-hop, 2 tính toán (có `expected_number`), 2 không có căn cứ, 2 không dấu/viết tắt.

- **Gold:** tất cả đều đã đối chiếu với nguyên văn chunk; script xác nhận mọi gold tồn tại trong corpus.
- **Trường `acceptable`:** chứa các Điều cũng chấp nhận được, ví dụ Điều 53 Luật BHXH dẫn lại Điều 139 BLLĐ.
- **Dev set dùng để tinh chỉnh.** Test set (≥ 40 câu) sẽ viết ở tuần 3 và không được dùng để sửa prompt.

## Vấn đề đã biết (chưa sửa, có chủ đích)

- **Điều 55 Luật BHXH 2024:** nguồn gộp tiêu đề và câu đầu vào cùng một dòng, nên `dieu_title` là cả câu. Chỉ 1 trường hợp, không sửa tay.
- **Tham chiếu không ghi "của":** nghị định ghi "khoản 4 Điều 21" (ngụ ý của BLLĐ) bị gán nhầm vào chính nghị định. Heuristic có ghi chú `ponytail:`, agent đọc được ngữ cảnh nên chấp nhận.
- **Phụ lục bị loại** (mẫu biểu). Riêng **phụ lục danh mục địa bàn vùng của NĐ 293/2025 không có trong dữ liệu nguồn**, nên chưa trả lời được câu "Quận X thuộc vùng mấy".
- **Breadcrumb dài** (tiêu đề Chương có thể tới ~60 từ). Sẽ làm ablation có/không breadcrumb ở tuần 2.
- **Ước lượng token:** `MAX_WORDS = 300` đang đếm âm tiết, chưa đo bằng tokenizer thật. Hiệu chỉnh ở tuần 2.
- **Nội dung lỗi thời** về tên cơ quan (Bộ/Sở LĐTBXH đã sáp nhập năm 2025) trong văn bản gốc. Ngoài phạm vi chunking.

## Điểm cần kiểm tra bằng tay

1. Trạng thái hiệu lực Luật BHXH 2024 trên vbpl.vn (xác nhận việc ghi đè).
2. NĐ 12/2022/NĐ-CP đã bị sửa đổi/thay thế sau 01/07/2025 chưa (ảnh hưởng câu d11).
3. Điều khoản sử dụng gốc của dữ liệu Zalo AI 2021.

## Tuần 2

BM25 (âm tiết vs tách từ underthesea vs + từ điển viết tắt), dense (bge-m3 vs Vietnamese_Embedding); script `eval_retrieval` cho Hit@k/MRR@10/Recall@10 trên Zalo + dev set; đo token thật để chỉnh `MAX_WORDS`; ablation breadcrumb.
