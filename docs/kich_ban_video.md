# Kịch bản video demo (2–3 phút)

Mục tiêu: người xem thấy được 3 điều trong 3 phút. (1) Câu trả lời luôn có trích dẫn mở ra được nguyên văn. (2) Agent tự tìm lại hoặc tự tính khi cần, và panel trace cho thấy điều đó. (3) Câu ngoài phạm vi thì bị từ chối.

## Chuẩn bị

- Chạy app trên máy có GPU để rerank được bật: `.venv\Scripts\python app.py`, rồi mở http://127.0.0.1:7860. Đợi khoảng 1 phút để model nạp xong.
- Gemini cho 500 request/ngày; mỗi câu tốn khoảng 2 request. Nên quay vào đầu ngày, khi quota còn nhiều.
- **Chạy thử cả 5 câu một lần trước khi quay**, để chắc model trả lời đúng. Sau đó bấm "Cuộc hội thoại mới" rồi mới bắt đầu quay.
- Phóng to trình duyệt khoảng 125% cho chữ dễ đọc. Tắt thông báo Windows (Focus assist).
- Công cụ quay: Snipping Tool của Windows 11 (chế độ quay video) hoặc OBS. Độ phân giải 1080p, không cần thu tiếng nếu bạn dùng phụ đề.

## Các cảnh

| Thời gian | Thao tác | Lời thoại / phụ đề gợi ý |
|---|---|---|
| 0:00–0:15 | Màn hình app, chưa hỏi gì | "Trợ lý tra cứu luật lao động: mọi câu trả lời phải dẫn tới Điều, khoản cụ thể trong 9 văn bản luật." |
| 0:15–0:45 | Gõ: *Công ty bắt tôi đặt cọc 5 triệu mới cho vào làm, vậy có đúng luật không?* Bấm mở khối Điều 17 trong phần "Căn cứ" | "Câu hỏi đời thường, không dùng từ luật. Bấm vào trích dẫn là thấy nguyên văn Điều 17 Bộ luật Lao động." |
| 0:45–1:00 | Chỉ vào panel "Agent đã làm gì" bên phải | "Panel bên phải là từng bước agent đã làm: tìm gì, gọi tool nào, mất bao lâu." |
| 1:00–1:35 | Bấm câu ví dụ *Công ty tôi ở vùng I, lương đóng BHTN bình quân 50 triệu...* | "Câu cần ghép hai văn bản: Luật Việc làm cho công thức 60%, nghị định lương tối thiểu cho mức trần. Phép tính do tool `calculate` làm bằng code, không để LLM tự nhân." |
| 1:35–2:05 | Bấm câu ví dụ không dấu *nghi phep nam duoc may ngay neu lam o cty 11 nam*, rồi gõ tiếp: *Vậy nếu làm việc nặng nhọc thì sao?* | "Gõ không dấu vẫn hiểu. Câu hỏi tiếp theo được viết lại thành câu đầy đủ nhờ memory hội thoại." |
| 2:05–2:30 | Gõ: *Lương 20 triệu một tháng thì phải đóng thuế thu nhập cá nhân bao nhiêu?* | "Thuế không nằm trong 9 văn bản. Agent tìm lại một lần rồi từ chối, không bịa." |
| 2:30–2:50 | Chuyển sang trang Space tĩnh, cuộn tới bảng "Kết quả đo" | "Trong 63 câu, V6e trả lời 54 câu có căn cứ và từ chối đúng 9 câu ngoài phạm vi. Bộ chấm tự động ghi nhận 17/21 đáp số đúng." |

## Sau khi quay

- Cắt đoạn chờ model trả lời nếu dài hơn khoảng 3 giây. Ghi chú trên video rằng các đoạn chờ đã được cắt.
- Lưu thành `static_space/demo.mp4`, dưới 50 MB.
- Chạy `python src/build_static.py` để trang tự nhúng video, rồi upload lại:

```powershell
.venv\Scripts\hf upload quocngo/VietLabor-RAG static_space . --repo-type space --commit-message "Add demo video"
```
