# 01 — Đề xuất & lựa chọn đề tài

> Ngày lập: 13/12/2026. Mọi con số về giới hạn gói miễn phí, tên model, phiên bản thư viện được tra cứu ngày lập tài liệu; chỗ nào chưa xác minh được từ nguồn chính thức được ghi **[cần kiểm tra]**.

## Tiêu chí chọn đề tài

Nhà tuyển dụng AI Engineer Intern sẽ hỏi 3 câu: *Bạn đo chất lượng bằng gì? Phần tiếng Việt khó ở đâu, bạn xử lý thế nào? Vì sao chọn A mà không chọn B?* Nên một đề tài tốt phải có:

1. **Ground truth để đo được**: có sẵn benchmark công khai hoặc tự tạo được bộ test có đáp án rõ ràng.
2. **Dữ liệu hợp pháp, ổn định**: không vướng bản quyền, không phải scrape trang cấm crawl.
3. **Lý do thật để dùng agent**, chứ không chỉ "RAG + gọi thêm 1 API cho đẹp".
4. **Vừa sức 4–6 tuần** cho 1 người, chạy được với ngân sách 0 đồng.

---

## Đề tài A — Trợ lý tra cứu pháp luật lao động có trích dẫn điều khoản

| Mục | Nội dung |
|---|---|
| **Bài toán** | Người lao động/HR hỏi các câu như "Nghỉ việc không báo trước thì bị gì?", "Trợ cấp thôi việc của tôi là bao nhiêu?". Câu trả lời trên mạng thường không ghi căn cứ, dẫn văn bản đã hết hiệu lực hoặc tính sai. |
| **Người dùng mục tiêu** | Người lao động, nhân viên HR/C&B ở doanh nghiệp vừa và nhỏ, sinh viên luật. |
| **Nguồn dữ liệu** | (1) Văn bản quy phạm pháp luật trên **vbpl.vn** (CSDL quốc gia về VBQPPL, Bộ Tư pháp): Bộ luật Lao động 2019 (45/2019/QH14), Nghị định 145/2020/NĐ-CP, Luật BHXH 2024 (41/2024/QH15), nghị định lương tối thiểu vùng hiện hành **[cần kiểm tra số hiệu & hiệu lực tại thời điểm crawl]**. VBQPPL không thuộc phạm vi bảo hộ quyền tác giả theo Luật SHTT (Điều 15) **[cần kiểm tra số điều sau sửa đổi 2022]**. (2) **Zalo AI Legal Text Retrieval 2021**: ~61.060 điều luật, 2.556 query train / 640 query eval (theo bảng trong paper NAACL 2025); bản đóng gói trên HF `GreenNode/zalo-ai-legal-text-retrieval-vn` **[cần kiểm tra license]**. |
| **Khác chatbot RAG thường** | • Chunk theo cấu trúc Điều/Khoản/Điểm, trả lời **bắt buộc kèm trích dẫn** "Điều X, khoản Y, văn bản Z" và có bước kiểm tra trích dẫn tồn tại trong context. • Tool `get_article` để **đi theo tham chiếu chéo** ("theo quy định tại khoản 1 Điều 36…"). • Tool `check_validity` cảnh báo văn bản hết hiệu lực / bị sửa đổi. • Tool `calculate` cho phép tính tiền (trợ cấp thôi việc, lương làm thêm giờ) thay vì để LLM tự nhẩm. • **Từ chối** khi không đủ căn cứ. • Đo retrieval trên **benchmark công khai** (Zalo Legal), không chỉ bộ test tự chế. |
| **Độ khó** | 4/5 |
| **Thời gian** | 5–6 tuần |

## Đề tài B — Trợ lý quy chế học vụ cho sinh viên

| Mục | Nội dung |
|---|---|
| **Bài toán** | Sinh viên không biết mình có bị cảnh báo học vụ, đủ điều kiện tốt nghiệp, được học vượt hay không; quy chế dài và rải rác ở nhiều văn bản. |
| **Người dùng mục tiêu** | Sinh viên đại học, cố vấn học tập. |
| **Nguồn dữ liệu** | Thông tư 08/2021/TT-BGDĐT (Quy chế đào tạo trình độ đại học) trên vbpl.vn; quy chế/sổ tay sinh viên công khai của 1 trường (là văn bản hành chính nội bộ, **[cần kiểm tra]** điều khoản sử dụng của trường trước khi đưa lên repo công khai). |
| **Khác chatbot RAG thường** | Tool tính GPA hệ 4/hệ 10, kiểm tra điều kiện tốt nghiệp từ bảng điểm người dùng nhập; agent kết hợp quy chế Bộ + quy chế trường (ưu tiên văn bản riêng của trường khi mâu thuẫn). |
| **Độ khó** | 2/5 |
| **Thời gian** | 3–4 tuần |

## Đề tài C — Trợ lý thủ tục hành chính công (lập checklist hồ sơ)

| Mục | Nội dung |
|---|---|
| **Bài toán** | Người dân không biết làm thủ tục X cần giấy tờ gì, nộp ở đâu, lệ phí bao nhiêu, mất bao lâu. |
| **Người dùng mục tiêu** | Người dân, người mới chuyển nơi ở, chủ hộ kinh doanh. |
| **Nguồn dữ liệu** | CSDL quốc gia về thủ tục hành chính trên Cổng Dịch vụ công quốc gia (dichvucong.gov.vn). **[cần kiểm tra]** điều khoản sử dụng/robots.txt; dữ liệu thay đổi nhiều sau đợt sắp xếp đơn vị hành chính 2025 nên dễ lỗi thời **[cần kiểm tra]**. |
| **Khác chatbot RAG thường** | Agent hỏi lại để làm rõ tình huống (ví dụ: cá nhân hay doanh nghiệp, tỉnh nào), sinh checklist hồ sơ có cấu trúc (JSON → bảng), tính tổng lệ phí. |
| **Độ khó** | 3/5 |
| **Thời gian** | 4–5 tuần |

---

## Bảng so sánh

| Tiêu chí | A. Pháp luật lao động | B. Quy chế học vụ | C. Thủ tục hành chính |
|---|---|---|---|
| Đo lường được | ⭐⭐⭐ Có benchmark công khai (Zalo Legal) + bộ test tự tạo có điều khoản làm ground truth | ⭐⭐ Chỉ có bộ test tự tạo, corpus nhỏ (vài chục trang) nên retrieval gần như "bài dễ" | ⭐⭐ Tự tạo, nhưng câu trả lời dạng danh sách khó chấm |
| Tính hợp pháp dữ liệu | ⭐⭐⭐ VBQPPL không bị bảo hộ quyền tác giả | ⭐⭐ Thông tư OK; quy chế trường cần kiểm tra | ⭐⭐ Cần kiểm tra điều khoản cổng |
| Độ khó tiếng Việt thật sự | ⭐⭐⭐ Văn bản dài, cấu trúc phân cấp, tham chiếu chéo, thuật ngữ, viết tắt (NLĐ, NSDLĐ, HĐLĐ) | ⭐⭐ | ⭐⭐ |
| Lý do dùng agent | ⭐⭐⭐ Tham chiếu chéo, kiểm tra hiệu lực, tính toán, câu hỏi nhiều ý | ⭐⭐ Tính GPA | ⭐⭐ Hỏi lại + checklist |
| Độ lớn corpus | Vừa (vài nghìn chunk cho app; 61k cho benchmark) | Rất nhỏ | Lớn, nhiều trường không đồng nhất |
| Rủi ro | Phạm vi dễ phình; trả lời sai có hậu quả → phải có disclaimer & từ chối | Đề tài phổ biến, khó nổi bật | Dữ liệu biến động; phụ thuộc cổng nhà nước |
| Độ khó / thời gian | 4/5 — 5–6 tuần | 2/5 — 3–4 tuần | 3/5 — 4–5 tuần |
| Giá trị trên CV | Cao: so sánh được với số liệu công khai, thể hiện retrieval engineering | Trung bình | Khá |

## Lựa chọn: **Đề tài A — Trợ lý tra cứu pháp luật lao động có trích dẫn**

Lý do:

1. **Đo được một cách khách quan.** Retrieval được chấm trên Zalo Legal 2021, một benchmark mà người phỏng vấn ở Việt Nam có thể đã biết. Số liệu Hit@k/MRR so sánh được với baseline BM25/bge-m3, không phải con số tự đặt ra.
2. **Có lý do thật để dùng agent**, không phải agent cho có: văn bản luật tham chiếu chéo nhau (cần `get_article`), có hiệu lực theo thời gian (cần `check_validity`), câu hỏi về tiền cần tính đúng (cần `calculate`). Mỗi tool giải quyết một lỗi đo được của RAG thuần.
3. **Dữ liệu sạch về pháp lý**, lấy từ nguồn chính thống của Bộ Tư pháp.
4. **Kiểm soát được phạm vi.** App chỉ phục vụ **luật lao động + BHXH** (khoảng 5–8 văn bản). Benchmark Zalo chỉ dùng để chấm retrieval, không đưa vào app. Nhờ vậy vừa sức 1 người trong 6 tuần.

Rủi ro chính và cách giảm:

| Rủi ro | Cách giảm |
|---|---|
| Phình phạm vi (muốn thêm luật khác) | Chốt danh sách văn bản ở tuần 1; mọi văn bản thêm sau tuần 1 ghi vào "future work" |
| Trả lời sai gây hiểu lầm pháp lý | Bắt buộc trích dẫn, từ chối khi rerank score thấp, disclaimer "không phải tư vấn pháp lý" |
| Corpus Zalo 61k chunk embed chậm trên CPU | Embed 1 lần trên GPU miễn phí (Colab/Kaggle, **[cần kiểm tra]** quota hiện tại), lưu file vector lại |
| Văn bản Zalo 2021 đã cũ | Chỉ dùng để đo retrieval, ghi rõ trong README |

## Nguồn tham khảo

- [Zalo Legal trên Hugging Face (GreenNode)](https://huggingface.co/datasets/GreenNode/zalo-ai-legal-text-retrieval-vn)
- [Paper NAACL 2025 có bảng thống kê ZaloLegal2021](https://preview.aclanthology.org/moar-dois/2025.naacl-short.12.pdf)
- [Improving Vietnamese Legal Document Retrieval using Synthetic Data (arXiv 2412.00657)](https://arxiv.org/pdf/2412.00657)
- [VLQA — Vietnamese Legal QA dataset (arXiv 2507.19995)](https://arxiv.org/abs/2507.19995v1)
- [Bàn luận về việc VBQPPL không được bảo hộ quyền tác giả (Luật Minh Khuê, nguồn thứ cấp)](https://luatminhkhue.vn/van-ban-phap-luat-co-duoc-bao-ho-quyen-so-huu-tri-tue-khong.aspx)
