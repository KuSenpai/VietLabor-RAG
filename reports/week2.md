# Báo cáo tuần 2: Baseline retrieval & benchmark

Ngày: 13/12/2026

## Tóm tắt

- **Retriever tốt nhất là dense `Vietnamese_Embedding`.** Trên Zalo Legal (788 câu, 61.425 điều) đạt **MRR@10 0,803** (95% CI 0,780–0,826) và Hit@10 0,939. BM25 tốt nhất chỉ đạt 0,666, bge-m3 gốc đạt 0,657.
- **Với BM25, bigram âm tiết tốt hơn tách từ.** Bigram đạt MRR 0,666, còn tách từ bằng pyvi hay underthesea đều chỉ 0,593. Bigram cũng đơn giản hơn: không cần thư viện NLP, và index nhanh hơn nhiều so với 24 phút tách từ bằng underthesea.
- **BM25 và dense bổ sung cho nhau.** Gộp top-10 của hai bên thì tối đa đạt Hit@10 0,966 (dense một mình 0,939). Đây là căn cứ để làm hybrid ở tuần 3.
- **Câu hỏi không dấu làm hỏng mọi retriever.** Cả hai câu không dấu trong dev set không vào nổi top 10 ở bất kỳ cấu hình nào. Từ điển viết tắt không cải thiện gì đo được. Cả hai vấn đề sẽ giao cho bước LLM viết lại truy vấn ở tuần 3.

## Kết quả so với deliverable

| Deliverable (theo `docs/03_lo_trinh_va_cv.md`) | Trạng thái |
|---|---|
| Bảng retrieval V0–V3 trên **Zalo Legal** | ✅ |
| Bảng retrieval trên **dev set** | ✅ |
| Script chạy lại bằng 1 lệnh | ✅ `python src/eval_retrieval.py --dataset zalo` (cache tách từ và embedding trong `data/cache/`) |
| Đo token thật để hiệu chỉnh `MAX_WORDS` | ✅ 1,14 token/âm tiết, giữ 300 |
| Ablation breadcrumb | ✅ trên dev, không có khác biệt đo được |

Ánh xạ sang các biến thể trong `docs/02`:

| Biến thể | Config |
|---|---|
| V0 | `bm25_syl` |
| V1 | `bm25_pyvi_abbr` (tách từ + viết tắt); thêm `bm25_bigram` và `bm25_word` để so |
| V2 | `dense_bge-m3` |
| V3 | `dense_vn-emb` |

## Thiết lập

- **Chấm ở cấp Điều.** Lấy top-100 chunk, gộp các chunk cùng Điều và giữ thứ hạng của chunk đầu tiên. Gold của Zalo cũng ở cấp Điều.
- **Metric:** Hit@1/5/10; MRR@10 kèm **95% bootstrap CI** (1.000 lần lấy mẫu lại câu hỏi, seed 0); Recall@10.
- **So sánh theo cặp:** đếm số câu thắng/hoà/thua theo reciprocal rank@10, trên cùng bộ câu.
- **BM25:** tự viết bằng ma trận thưa scipy (k1 = 1,2, b = 0,75, idf kiểu Lucene). Test so điểm với công thức tính tay (`tests/test_retrieval.py`).
- **Dense:**
  - Model: `AITeamVN/Vietnamese_Embedding` (rev `dea33aa`) và `BAAI/bge-m3` (rev `5617a9f`).
  - Chạy fp16 trên RTX 3050 Laptop 4 GB, `max_seq_length = 512`, `batch_size = 2`, vector chuẩn hoá L2.
  - Tìm kiếm chính xác bằng phép nhân ma trận numpy, không dùng ANN nên không có sai số xấp xỉ.
  - Theo model card, cả hai model không cần prefix cho query và không cần tách từ ở đầu vào.
- **Phiên bản:** torch 2.14.1+cu130, transformers 5.27.1, sentence-transformers 6.3.0, underthesea 9.5.0, pyvi 0.1.1.

## Kết quả trên Zalo Legal (788 câu, 61.425 điều)

Cột cuối so mỗi dòng với dòng ngay trên nó (thắng/hoà/thua).

| Config | Hit@1 | Hit@5 | Hit@10 | MRR@10 (95% CI) | Recall@10 | ms/câu | vs dòng trên |
|---|---|---|---|---|---|---|---|
| V0 `bm25_syl` | 0,443 | 0,758 | 0,826 | 0,577 (0,548–0,605) | 0,826 | 2,3 | – |
| `bm25_bigram` | 0,543 | 0,830 | 0,883 | **0,666** (0,639–0,694) | 0,883 | 2,4 | 246/458/84 |
| `bm25_pyvi` | 0,458 | 0,783 | 0,859 | 0,593 (0,566–0,620) | 0,859 | 2,6 | 100/462/226 |
| V1 `bm25_pyvi_abbr` | 0,451 | 0,786 | 0,862 | 0,591 (0,562–0,618) | 0,861 | 1,7 | 8/769/11 |
| `bm25_word` (underthesea) | 0,454 | 0,777 | 0,867 | 0,593 (0,564–0,621) | 0,866 | 2,2 | 108/590/90 |
| V2 `dense_bge-m3` | 0,539 | 0,817 | 0,892 | 0,657 (0,629–0,684) | 0,891 | 34,5 | 266/348/174 |
| V3 `dense_vn-emb` | **0,718** | **0,911** | **0,939** | **0,803** (0,780–0,826) | **0,938** | 49,9 | 260/470/58 |

Các cặp so sánh quan trọng:

| Cặp | Thắng/hoà/thua (theo câu) |
|---|---|
| `bm25_bigram` → `dense_vn-emb` | 269/431/88 |
| `bm25_bigram` → `dense_bge-m3` | 202/374/212 (ngang nhau) |
| `bm25_pyvi` → `bm25_word` | 97/607/84 (ngang nhau) |

Về cột ms/câu:
- Thời gian đã tính cả mã hoá câu hỏi; index và embedding corpus được tính sẵn từ trước.
- Với dense, phần lớn thời gian nằm ở phép nhân ma trận 61k × 1024 trên CPU.

**Kiểm tra chéo với model card của Vietnamese_Embedding.** Card báo kết quả trên **tập train** Zalo, độ dài tối đa 2.048 token: Vietnamese_Embedding MRR@10 0,818, bge-m3 0,682. Ở đây chạy trên tập test, cắt 512 token, ra 0,803 và 0,657. Cùng thứ tự và chênh lệch tương đương, nên pipeline đánh giá có vẻ đúng.

**Có thể bị rò rỉ dữ liệu (data contamination) [cần kiểm tra].** Card ghi model "not trained on" tập train Zalo 2021 nhưng không nói gì về tập test. Card cũng không công bố nguồn 300k bộ ba (triplet) dùng để fine-tune. Con số 0,803 nên hiểu là cận trên, cho tới khi xác minh được.

## Kết quả trên dev set (18 câu có đáp án, 1.118 chunk luật lao động)

| Config | Hit@1 | Hit@5 | Hit@10 | MRR@10 (95% CI) | Recall@10 | vs dòng trên |
|---|---|---|---|---|---|---|
| `bm25_syl` | 0,278 | 0,667 | 0,778 | 0,425 (0,254–0,608) | 0,722 | – |
| `bm25_bigram` | 0,444 | 0,833 | 0,889 | 0,624 (0,443–0,796) | 0,861 | 8/10/0 |
| `bm25_pyvi` | 0,278 | 0,778 | 0,889 | 0,490 (0,334–0,645) | 0,861 | 2/9/7 |
| `bm25_word` | 0,389 | 0,722 | 0,833 | 0,533 (0,350–0,706) | 0,806 | 2/12/4 |
| `bm25_bigram_abbr` | 0,444 | 0,833 | 0,889 | 0,624 (0,443–0,796) | 0,861 | (giống hệt `bm25_bigram`) |
| `bm25_bigram_nobc` | 0,500 | 0,722 | 0,889 | 0,618 (0,433–0,806) | 0,861 | 3/12/3 |
| `dense_bge-m3` | 0,667 | 0,889 | 0,889 | 0,769 (0,602–0,917) | 0,833 | 6/10/2 |
| `dense_vn-emb` | 0,722 | 0,889 | 0,889 | 0,806 (0,639–0,944) | 0,861 | 2/16/0 |
| `dense_vn-emb_nobc` | 0,778 | 0,889 | 0,889 | 0,833 (0,667–0,972) | 0,861 | 2/15/1 |
| `dense_vn-emb_abbr` | 0,722 | 0,889 | 0,889 | 0,792 (0,611–0,944) | 0,861 | 1/15/2 |

Ghi chú:
- `_nobc` nghĩa là embed hoặc index chunk mà không kèm dòng breadcrumb. `_abbr` nghĩa là bung từ viết tắt trong câu hỏi.
- Bỏ cột ms/câu vì trên dev con số này bị lần nạp model ở câu đầu tiên làm sai lệch.
- Với 18 câu, CI của MRR rộng khoảng ±0,17, nên dev **chỉ dùng để soi lỗi, không dùng để kết luận**. Kết luận chính dựa trên Zalo.

Thứ hạng từng câu với các config chính (None = không có trong top 100):

| Câu | Loại | bigram | bge-m3 | vn-emb | vn-emb_nobc |
|---|---|---|---|---|---|
| d05 | single_hop | 7 | 1 | 1 | 1 |
| d11 | situation | 4 | 1 | 1 | 2 |
| d13 | multi_hop | 2 | 3 | 2 | 1 |
| d16 | calculation | 3 | 2 | 1 | 1 |
| **d19** | no_diacritics | None | None | None | 53 |
| **d20** | no_diacritics | None | None | 51 | 17 |

Mười hai câu còn lại có thứ hạng 1–2 ở mọi config trên. Bỏ hai câu không dấu ra thì `dense_vn-emb` gần như hoàn hảo trên dev. Điều đó cũng cho thấy dev set hiện còn quá dễ; test set 70 câu ở tuần 3 cần nhiều câu khó hơn.

## Phát hiện

1. **Bigram âm tiết tốt hơn tách từ, và tách từ bằng công cụ nào cũng như nhau.**
   - pyvi và underthesea cho MRR bằng nhau (0,593; theo cặp 97/607/84). Bigram vượt cả hai, với CI không chồng nhau.
   - Ví dụ tiêu biểu: câu hỏi viết "đảm bảo", còn văn bản luật viết "bảo đảm" (cách viết chuẩn trong văn bản quy phạm). Sau khi tách từ, `đảm_bảo` và `bảo_đảm` là hai token khác hẳn nhau nên không khớp. Bigram thì vẫn giữ unigram "đảm", "bảo" và được cộng thêm điểm khi các cụm đi đúng thứ tự (`hạ_tầng`, `kỹ_thuật`).
   - Tóm lại, tách từ biến một lỗi phân đoạn thành mất khớp hoàn toàn, còn bigram thì chỉ giảm điểm từ từ.
   - Đây cũng là lựa chọn đơn giản hơn: không phụ thuộc thư viện NLP, index 61k điều không tốn 24 phút như underthesea.

2. **Model fine-tune cho tiếng Việt thắng rõ model đa ngữ gốc.** `Vietnamese_Embedding` vượt bge-m3 (0,803 so với 0,657; theo cặp 260/470/58). Hai model cùng kiến trúc và cùng chi phí (Vietnamese_Embedding fine-tune từ bge-m3), nên chọn Vietnamese_Embedding không có đánh đổi gì.

3. **bge-m3 gốc chỉ ngang BM25 bigram** (0,657 so với 0,666; theo cặp 202/374/212). Dense không mặc nhiên tốt hơn BM25; chất lượng phụ thuộc vào việc model có được tinh chỉnh cho miền/ngôn ngữ hay không.

4. **BM25 và dense bổ sung cho nhau** (bigram so với Vietnamese_Embedding trên Zalo):

   | | Số câu |
   |---|---|
   | Chỉ BM25 có gold trong top 10 | 21 |
   | Chỉ dense có gold trong top 10 | 65 |
   | Cả hai đều trượt | 27 |
   | BM25 xếp hạng 1, dense không | 54 |

   Giới hạn trên khi gộp hai bên (oracle) là Hit@10 0,966. Hybrid là bước có cơ sở chứ không phải làm cho đủ checklist.

5. **Câu hỏi không dấu là điểm mù của mọi retriever.**
   - Trên dev, d19 và d20 không vào top 10 ở bất kỳ config nào.
   - Vietnamese_Embedding chỉ đẩy được d20 lên hạng 51, hoặc hạng 17 khi bỏ breadcrumb.
   - Người dùng thật hay gõ không dấu, nên đây là lý do chính để có bước LLM viết lại truy vấn (khôi phục dấu và bung viết tắt) trước khi retrieve.

6. **Từ điển viết tắt không có tác dụng đo được.**

   | Bộ dữ liệu | Kết quả |
   |---|---|
   | Zalo | 8/769/11 (câu hỏi Zalo hầu như không viết tắt) |
   | Dev, BM25 | không đổi |
   | Dev, dense | 1/15/2 |

   Câu d20 có cả "NLĐ", "ko", "cty" nhưng vẫn trượt vì không dấu. Không đưa từ điển vào pipeline mặc định.

7. **Breadcrumb không tạo khác biệt đo được trên dev.**

   | | Có breadcrumb | Không breadcrumb |
   |---|---|---|
   | Dense (Vietnamese_Embedding) | 0,806 | 0,833 (theo cặp 2/15/1) |
   | BM25 bigram | 0,624 | 0,618 |

   Mọi chênh lệch đều nằm gọn trong CI. Vẫn giữ breadcrumb vì nó cần cho phần trích dẫn và ngữ cảnh đưa cho LLM. Sẽ đo lại trên test set lớn hơn.

## Sự cố kỹ thuật: embed chậm trên GPU 4 GB

Embed 61k điều mất nhiều thời gian hơn dự kiến. Có ba nguyên nhân, cả ba đều là chuyện bộ nhớ:

1. **Batch lớn tràn VRAM.**
   - Lần đo đầu chỉ đạt 0,8 doc/s.
   - Đã loại trừ phần tính toán: model nằm đúng trên `cuda:0`, fp16, và forward thuần 16×512 token chỉ mất 0,6 giây.
   - Nguyên nhân thật: GPU dùng chung với desktop (lúc rảnh các ứng dụng chiếm 0,1–1,8 GB). Batch 16 cần thêm bộ nhớ, và Windows (WDDM) đẩy phần dư sang RAM hệ thống, mọi truy cập phải đi qua PCIe.

   | batch | doc/s |
   |---|---|
   | 2 | **26,5** |
   | 4 | 14,6 |
   | 8 | 20,2 |
   | 16 | 2,1 |

2. **Chạy một mạch không giải phóng bộ nhớ đệm.** Lần chạy đầu với batch 2 không xong sau 4,5 giờ. Chuyển sang embed theo khối 2.000 điều, gọi `torch.cuda.empty_cache()` sau mỗi khối và lưu checkpoint từng khối thì Vietnamese_Embedding chạy hết 61k điều trong 30 phút (33–49 doc/s).
3. **Model cũ vẫn nằm trên GPU.** Khi chuyển sang bge-m3, Vietnamese_Embedding vẫn bị giữ trong cache `_loaded`. Hai model fp16 cùng lúc tràn khoảng 1 GB sang bộ nhớ dùng chung, nên tiến độ đứng ở 22.000 điều suốt hơn 30 phút. Đã sửa: `load_model` giờ giải phóng model cũ trước khi nạp model mới. Nhờ checkpoint, lần chạy lại tiếp tục từ 22.000 điều thay vì làm lại từ đầu.

Bài học rút ra: trên GPU nhỏ dùng chung với desktop, việc theo dõi VRAM và bộ nhớ dùng chung (shared memory) quan trọng hơn chọn batch size tối ưu. Ngoài ra, job chạy lâu phải có checkpoint và log tiến độ ngay từ đầu.

## Đo token thật

Tokenizer XLM-R của Vietnamese_Embedding, chạy trên 1.118 chunk:

| Chỉ số | Giá trị |
|---|---|
| Tỷ lệ | **1,14 token/âm tiết** (tuần 1 ước 1,3) |
| Thân chunk | median 208, p95 335, max 651 token |
| Breadcrumb | median 51, max 164 token |
| Chunk vượt 512 token (tính cả breadcrumb) | 3/1.118, bị cắt đuôi khi embed |

`MAX_WORDS = 300` tương đương khoảng 340 token, vẫn đúng mục tiêu nên giữ nguyên.

Điều luật trong Zalo dài hơn: median 216 token, p90 733, **18,6% điều vượt 512 token** và bị cắt khi embed. Đây là đánh đổi có chủ đích để vừa VRAM. Điều này có thể khiến dense bị thiệt ở các điều dài, nên kết quả dense trên Zalo nhiều khả năng hơi thấp hơn mức model có thể đạt.

## Quyết định cho tuần 3

| Quyết định | Lý do |
|---|---|
| BM25 dùng **bigram âm tiết**, bỏ pyvi và underthesea khỏi pipeline | Tốt hơn (0,666 so với 0,593), đơn giản hơn, index nhanh hơn |
| Dense dùng **Vietnamese_Embedding** | 0,803 so với 0,657 của bge-m3, cùng chi phí |
| **V4 = hybrid RRF** (bigram + Vietnamese_Embedding), đo trên Zalo và dev | Hai bên bổ sung cho nhau; oracle Hit@10 0,966 |
| Thêm bước **LLM viết lại truy vấn** (khôi phục dấu, bung viết tắt) | Câu không dấu trượt ở mọi config; từ điển viết tắt tĩnh không giúp được |
| Vector store: **numpy, tìm kiếm chính xác**; hoãn Qdrant | Corpus luật lao động chỉ 1.118 chunk (khoảng 2 MB vector). Zalo 61k vector chỉ dùng để đánh giá. Chỉ thêm Qdrant khi app cần cập nhật index hoặc lọc theo metadata |
| Giữ `MAX_WORDS = 300` và breadcrumb | Token thật khớp mục tiêu; breadcrumb không gây hại và cần cho trích dẫn |
| Test set 70 câu cần thêm câu khó, câu không dấu, câu viết tắt | Dev hiện tại quá dễ với dense |

## Còn mở / cần kiểm tra thủ công

- [cần kiểm tra] Vietnamese_Embedding có từng thấy tập test Zalo khi huấn luyện không (model card không công bố dữ liệu train).
- [cần kiểm tra] Các mục còn từ tuần 1: hiệu lực Luật BHXH 2024 trên vbpl.vn, NĐ 12/2022 có bị sửa sau 01/07/2025 không, điều khoản giấy phép gốc của Zalo.
- Chưa thử embed với `max_seq_length` lớn hơn 512, vì vướng VRAM.

## Cách chạy lại

Mất khoảng 1 giờ trên RTX 3050 4 GB. Lần đầu tự tải model; embedding được cache và checkpoint trong `data/cache/`.

```
python src/eval_retrieval.py --dataset zalo
python src/eval_retrieval.py --dataset dev --configs bm25_syl,bm25_bigram,bm25_pyvi,bm25_word,bm25_bigram_abbr,bm25_bigram_nobc,dense_bge-m3,dense_vn-emb,dense_vn-emb_nobc,dense_vn-emb_abbr
```

Kết quả chi tiết, kể cả thứ hạng từng câu, nằm trong `eval/results/retrieval_{zalo,dev}.json`.
