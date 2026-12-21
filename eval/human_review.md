# Chấm tay 20 câu trả lời (V5, test set)

Mục đích: đo độ đồng thuận giữa LLM-judge và người. **Chấm độc lập, đừng xem kết quả judge trước.**

Với mỗi câu, đọc câu trả lời và các trích đoạn được đưa cho LLM, rồi điền vào `eval/human_labels.csv`:

- `faithful`: **1** nếu MỌI ý trong câu trả lời đều có căn cứ trong trích đoạn (kể cả phép tính đúng); **0** nếu có ít nhất 1 ý sai, tính sai, hoặc không có căn cứ.
- `relevance`: **5** đúng trọng tâm và đủ ý · **3** có liên quan nhưng thiếu ý chính · **1** lạc đề (được dùng 2, 4).
- `ghi_chu`: tuỳ chọn, ví dụ ý nào sai.

Không cần đọc hết mọi trích đoạn: chỉ cần tra các trích dẫn mà câu trả lời nêu ra.

---

## t02 (single_hop)

**Câu hỏi:** Tôi mới đi làm và đóng bảo hiểm chưa đủ 6 tháng thì tiền trợ cấp thai sản được tính thế nào?

**Câu trả lời:**

Đối với người lao động đóng bảo hiểm xã hội bắt buộc chưa đủ 06 tháng, trợ cấp thai sản được tính như sau:

- **Đối với các trường hợp quy định tại Điều 51, Điều 52, các khoản 2, 5, 6 và 7 Điều 53, các khoản 1, 2 và 4 Điều 54, khoản 2 Điều 55 và Điều 57:** Mức trợ cấp thai sản một tháng bằng mức bình quân tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc của các tháng đã đóng [175027:59:1].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[175027:59]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 2. Chế độ thai sản > Điều 59. Trợ cấp thai sản > Khoản 1–3
1. Trợ cấp thai sản một tháng của người lao động quy định tại các điều 51, 52, 53, 54, 55, 56 và 57 của Luật này bằng 100% mức bình quân tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc của 06 tháng gần nhất trước khi nghỉ việc hưởng chế độ thai sản.
Đối với người lao động đóng bảo hiểm xã hội bắt buộc chưa đủ 06 tháng thì trợ cấp thai sản của người lao động quy định tại Điều 51, Điều 52, các khoản 2, 5, 6 và 7 Điều 53, các khoản 1, 2 và 4 Điều 54, khoản 2 Điều 55 và Điều 57 của Luật này là mức bình quân tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc của các tháng đã đóng.
2. Trợ cấp thai sản một ngày đối với trường hợp quy định tại Điều 51 và khoản 2 Điều 53 của Luật này được tính bằng trợ cấp thai sản một tháng chia cho 24 ngày.
3. Trợ cấp thai sản khi sinh con, nhận con khi nhờ mang thai hộ hoặc nhận nuôi con nuôi dưới 06 tháng tuổi được tính theo mức trợ cấp thai sản quy định tại khoản 1 Điều này, trường hợp có ngày lẻ hoặc trường hợp quy định tại Điều 52 và Điều 57 của Luật này thì mức trợ cấp mỗi ngày được tính bằng mức trợ cấp thai sản một tháng chia cho 30 ngày.

**[152668:8]** Nghị định 145/2020/NĐ-CP > Chương III. Hợp đồng lao động > Mục 2. Chấm dứt hợp đồng lao động > Điều 8. Trợ cấp thôi việc, trợ cấp mất việc làm > Khoản 3, điểm b–c
3. Thời gian làm việc để tính trợ cấp thôi việc, trợ cấp mất việc làm là tổng thời gian người lao động đã làm việc thực tế cho người sử dụng lao động trừ đi thời gian người lao động đã tham gia bảo hiểm thất nghiệp theo quy định của pháp luật về bảo hiểm thất nghiệp và thời gian làm việc đã được người sử dụng lao động chi trả trợ cấp thôi việc, trợ cấp mất việc làm, trong đó:
b) Thời gian người lao động đã tham gia bảo hiểm thất nghiệp bao gồm: thời gian người lao động đã tham gia bảo hiểm thất nghiệp theo quy định của pháp luật và thời gian người lao động thuộc diện không phải tham gia bảo hiểm thất nghiệp theo quy định của pháp luật nhưng được người sử dụng lao động chi trả cùng với tiền lương của người lao động một khoản tiền tương đương với mức người sử dụng lao động đóng bảo hiểm thất nghiệp cho người lao động theo quy định của pháp luật về lao động, bảo hiểm thất nghiệp.
c) Thời gian làm việc để tính trợ cấp thôi việc, trợ cấp mất việc làm của người lao động được tính theo năm (đủ 12 tháng); trường hợp có tháng lẻ ít hơn hoặc bằng 06 tháng được tính bằng 1/2 năm, trên 06 tháng được tính bằng 01 năm làm việc.

**[175027:59]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 2. Chế độ thai sản > Điều 59. Trợ cấp thai sản > Khoản 4–5
4. Trợ cấp thai sản của lao động nữ mang thai hộ, lao động nữ nhờ mang thai hộ được thực hiện theo quy định tại các khoản 1, 2 và 3 Điều này và được tính trên cơ sở mức bình quân tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc theo quy định tại Điều này trước khi nghỉ việc hưởng chế độ thai sản của lao động nữ mang thai hộ, lao động nữ nhờ mang thai hộ.
5. Bộ trưởng Bộ Lao động - Thương binh và Xã hội quy định việc tính, việc xác định điều kiện đối với từng trường hợp hưởng chế độ thai sản.

**[175027:50]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 2. Chế độ thai sản > Điều 50. Đối tượng và điều kiện hưởng chế độ thai sản > Khoản 4–5
4. Đối tượng đủ điều kiện quy định tại khoản 2 hoặc khoản 3 hoặc khoản 5 Điều này mà chấm dứt hợp đồng lao động, hợp đồng làm việc hoặc thôi việc trước thời điểm sinh con hoặc nhận con khi nhờ mang thai hộ hoặc nhận nuôi con nuôi dưới 06 tháng tuổi thì vẫn được hưởng chế độ thai sản theo quy định tại các điều 53, 54, 55 và 56 và các khoản 1, 2 và 3 Điều 58 của Luật này. Thời gian hưởng chế độ thai sản không được tính là thời gian đóng bảo hiểm xã hội.
5. Đối tượng quy định tại điểm b khoản 1 Điều này đã đóng bảo hiểm xã hội bắt buộc từ đủ 06 tháng trở lên trong thời gian 24 tháng liền kề trước khi sinh con đối với trường hợp phải nghỉ việc để điều trị vô sinh.

**[175027:53]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 2. Chế độ thai sản > Điều 53. Thời gian nghỉ việc hưởng chế độ thai sản khi sinh con > Khoản 6–9
6. Trường hợp cha hoặc người trực tiếp nuôi dưỡng không nghỉ việc theo quy định tại khoản 5 Điều này thì ngoài tiền lương còn được hưởng trợ cấp thai sản đối với thời gian còn lại của người mẹ kể từ ngày liền kề sau ngày người mẹ chết theo quy định tại khoản 1 Điều này.
7. Trường hợp chỉ có cha tham gia bảo hiểm xã hội bắt buộc mà mẹ chết sau khi sinh con hoặc gặp rủi ro sau khi sinh mà không đủ sức khỏe để chăm sóc con theo xác nhận của cơ sở khám bệnh, chữa bệnh thì cha được nghỉ việc hưởng chế độ thai sản cho đến khi con đủ 06 tháng tuổi.
8. Đối với trường hợp lao động nữ sinh con, người lao động nhận nuôi con nuôi dưới 06 tháng tuổi, lao động nữ mang thai hộ khi sinh con, lao động nữ nhờ mang thai hộ thì thời gian nghỉ việc hưởng chế độ thai sản được tính là thời gian đóng bảo hiểm xã hội bắt buộc, người lao động và người sử dụng lao động không phải đóng bảo hiểm xã hội.
Đối với các trường hợp khác mà có thời gian nghỉ việc hưởng chế độ thai sản từ 14 ngày làm việc trở lên trong tháng thì thời gian này được tính là thời gian đóng bảo hiểm xã hội bắt buộc, người lao động và người sử dụng lao động không phải đóng bảo hiểm xã hội.
9. Thời gian nghỉ việc hưởng chế độ thai sản quy định tại các khoản 1, 4, 5, 6 và 7 Điều này tính cả ngày nghỉ lễ, tết, ngày nghỉ hằng tuần.

</details>

---

## t03 (single_hop)

**Câu hỏi:** Doanh nghiệp có khoảng 200 nhân viên thì bên phía người lao động cần cử bao nhiêu người tham gia đối thoại?

**Câu trả lời:**

Đối với doanh nghiệp sử dụng từ 150 người lao động đến dưới 300 người lao động (doanh nghiệp có khoảng 200 nhân viên), bên phía người lao động cần cử ít nhất từ 09 người đến 13 người tham gia đối thoại [152668:38:2:a:a3].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[152668:38]** Nghị định 145/2020/NĐ-CP > Chương V. Đối thoại tại nơi làm việc > Mục 1. Tổ chức đối thoại tại nơi làm việc > Điều 38. Số lượng, thành phần tham gia đối thoại > Khoản 2
2. Bên người lao động
a) Căn cứ điều kiện sản xuất, kinh doanh, tổ chức lao động, cơ cấu, số lượng lao động và các yếu tố bình đẳng giới, tổ chức đại diện người lao động tại cơ sở và nhóm đại diện đối thoại của người lao động xác định số lượng, thành phần tham gia đối thoại nhưng phải bảo đảm số lượng như sau:
a1) Ít nhất 03 người, nếu người sử dụng lao động sử dụng dưới 50 người lao động;
a2) Ít nhất từ 04 người đến 08 người, nếu người sử dụng lao động sử dụng từ 50 người lao động đến dưới 150 người lao động;
a3) Ít nhất từ 09 người đến 13 người, nếu người sử dụng lao động sử dụng từ 150 người lao động đến dưới 300 người lao động;
a4) Ít nhất từ 14 người đến 18 người, nếu người sử dụng lao động sử dụng từ 300 người lao động đến dưới 500 người lao động;
a5) Ít nhất từ 19 đến 23 người, nếu người sử dụng lao động sử dụng từ 500 đến dưới 1.000 người lao động;
a6) Ít nhất 24 người, nếu người sử dụng lao động sử dụng từ 1.000 người lao động trở lên.
b) Căn cứ số lượng người đại diện đối thoại của bên người lao động quy định tại điểm a khoản này, tổ chức đại diện người lao động tại cơ sở và nhóm đại diện đối thoại của người lao động xác định số lượng đại diện tham gia đối thoại tương ứng theo tỷ lệ thành viên của tổ chức và nhóm mình trên tổng số lao động của người sử dụng lao động.

**[152668:38]** Nghị định 145/2020/NĐ-CP > Chương V. Đối thoại tại nơi làm việc > Mục 1. Tổ chức đối thoại tại nơi làm việc > Điều 38. Số lượng, thành phần tham gia đối thoại > Khoản 1
Số lượng, thành phần tham gia đối thoại tại khoản 2 Điều 63 của Bộ luật Lao động được quy định như sau:
1. Bên người sử dụng lao động Căn cứ điều kiện sản xuất, kinh doanh, tổ chức lao động, người sử dụng lao động quyết định số lượng, thành phần đại diện cho mình để tham gia đối thoại bảo đảm ít nhất 03 người, trong đó có người đại diện theo pháp luật của người sử dụng lao động và quy định trong quy chế dân chủ ở cơ sở tại nơi làm việc.

**[139264:69]** Bộ luật Lao động 2019 > Chương V. Đối thoại tại nơi làm việc, thương lượng tập thể, thỏa ước lao động tập thể > Mục 2. Thương lượng tập thể > Điều 69. Đại diện thương lượng tập thể tại doanh nghiệp
1. Số lượng người tham gia thương lượng tập thể của mỗi bên do các bên thỏa thuận.
2. Thành phần tham gia thương lượng tập thể của mỗi bên do bên đó quyết định.
Trường hợp bên người lao động có nhiều tổ chức đại diện tham gia thương lượng tập thể theo quy định tại khoản 2 Điều 68 của Bộ luật này thì tổ chức đại diện có quyền yêu cầu thương lượng quyết định số lượng đại diện của mỗi tổ chức tham gia thương lượng.
Trường hợp bên người lao động có nhiều tổ chức đại diện tham gia thương lượng tập thể theo quy định tại khoản 3 Điều 68 của Bộ luật này thì số lượng đại diện của mỗi tổ chức do các tổ chức đó thỏa thuận. Trường hợp không thỏa thuận được thì từng tổ chức xác định số lượng đại diện tham gia tương ứng theo số lượng thành viên của tổ chức mình trên tổng số thành viên của các tổ chức.
3. Mỗi bên thương lượng tập thể có quyền mời tổ chức đại diện cấp trên của mình cử người tham gia là đại diện thương lượng và bên kia không được từ chối. Đại diện thương lượng tập thể của mỗi bên không được vượt quá số lượng quy định tại khoản 1 Điều này, trừ trường hợp được bên kia đồng ý.

**[152668:39]** Nghị định 145/2020/NĐ-CP > Chương V. Đối thoại tại nơi làm việc > Mục 1. Tổ chức đối thoại tại nơi làm việc > Điều 39. Tổ chức đối thoại định kỳ tại nơi làm việc > Khoản 1–4
1. Người sử dụng lao động có trách nhiệm phối hợp với tổ chức đại diện người lao động tại cơ sở, nhóm đại diện đối thoại của người lao động tổ chức đối thoại định kỳ theo quy định tại điểm a khoản 2 Điều 63 của Bộ luật Lao động và quy chế dân chủ ở cơ sở tại nơi làm việc.
2. Thành phần tham gia đối thoại định kỳ là đại diện hai bên theo quy định tại khoản 3 Điều 38 Nghị định này. Thời gian, địa điểm, cách thức tổ chức đối thoại định kỳ do hai bên sắp xếp phù hợp với điều kiện thực tế và theo quy chế dân chủ ở cơ sở tại nơi làm việc.
3. Chậm nhất 05 ngày làm việc trước ngày bắt đầu tổ chức đối thoại định kỳ, các bên có trách nhiệm gửi nội dung đối thoại cho bên tham gia đối thoại.
4. Đối thoại định kỳ chỉ được tiến hành khi bên người sử dụng lao động có sự tham gia của người đại diện theo pháp luật hoặc người được ủy quyền và bên người lao động có sự tham gia của trên 70% tổng số thành viên đại diện quy định tại khoản 3 Điều 38 Nghị định này. Diễn biến đối thoại phải được ghi thành biên bản và có chữ ký của người đại diện theo pháp luật của người sử dụng lao động hoặc người được ủy quyền và chữ ký của người đại diện từng tổ chức đại diện người lao động (nếu có) và của người đại diện cho nhóm đại diện đối thoại của người lao động (nếu có).

**[152668:37]** Nghị định 145/2020/NĐ-CP > Chương V. Đối thoại tại nơi làm việc > Mục 1. Tổ chức đối thoại tại nơi làm việc > Điều 37. Trách nhiệm tổ chức đối thoại tại nơi làm việc > Khoản 3–5
3. Ngoài quy định tại khoản 1 và khoản 2 Điều này, người sử dụng lao động có trách nhiệm:
a) Cử đại diện bên người sử dụng lao động tham gia đối thoại tại nơi làm việc theo quy định;
b) Bố trí địa điểm, thời gian và các điều kiện vật chất cần thiết khác để tổ chức các cuộc đối thoại tại nơi làm việc;
c) Báo cáo tình hình thực hiện đối thoại và quy chế dân chủ ở cơ sở tại nơi làm việc với cơ quan quản lý nhà nước về lao động khi được yêu cầu.
4. Tổ chức đại diện người lao động tại cơ sở và nhóm đại diện đối thoại của người lao động có trách nhiệm:
a) Cử thành viên đại diện tham gia đối thoại theo quy định;
b) Tham gia ý kiến với người sử dụng lao động về nội dung quy chế dân chủ ở cơ sở tại nơi làm việc;
c) Lấy ý kiến người lao động, tổng hợp và chuẩn bị nội dung đề nghị đối thoại;
d) Tham gia đối thoại với người sử dụng lao động theo quy định tại khoản 2 Điều 63 của Bộ luật Lao động, Nghị định này và quy chế dân chủ ở cơ sở tại nơi làm việc.
5. Khuyến khích người sử dụng lao động và người lao động, tổ chức đại diện người lao động tiến hành đối thoại ngoài những trường hợp quy định tại khoản 2 Điều 63 của Bộ luật Lao động phù hợp với điều kiện tổ chức sản xuất, kinh doanh, tổ chức lao động tại nơi làm việc và quy định cụ thể trong quy chế dân chủ ở cơ sở tại nơi làm việc.

</details>

---

## t04 (single_hop)

**Câu hỏi:** Khi xảy ra đình công chưa đúng quy định, cơ quan nhà nước sẽ làm gì để hỗ trợ giải quyết?

**Câu trả lời:**

Khi xảy ra cuộc đình công không đúng trình tự, thủ tục, trong thời hạn 12 giờ kể từ khi nhận được thông báo về cuộc đình công, Chủ tịch Ủy ban nhân dân cấp huyện sẽ chủ trì và chỉ đạo cơ quan chuyên môn về lao động phối hợp với công đoàn cùng cấp, các cơ quan, tổ chức liên quan để thực hiện các việc sau: [139264:211]

- Trực tiếp gặp gỡ người sử dụng lao động và đại diện ban lãnh đạo tổ chức đại diện người lao động tại cơ sở để nghe ý kiến, hỗ trợ các bên tìm biện pháp giải quyết nhằm đưa hoạt động sản xuất, kinh doanh trở lại bình thường. [139264:211]
- Lập biên bản, tiến hành xử lý hoặc kiến nghị cơ quan có thẩm quyền xử lý nếu phát hiện có hành vi vi phạm pháp luật. [139264:211]
- Hướng dẫn, hỗ trợ các bên tiến hành các thủ tục giải quyết tranh chấp lao động theo quy định của Bộ luật Lao động tùy thuộc vào từng loại nội dung tranh chấp. [139264:211]

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:211]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 5. Đình công > Điều 211. Xử lý cuộc đình công không đúng trình tự, thủ tục
Trong thời hạn 12 giờ kể từ khi nhận được thông báo về cuộc đình công không tuân theo quy định tại các điều 200, 201 và 202 của Bộ luật này, Chủ tịch Ủy ban nhân dân cấp huyện chủ trì, chỉ đạo cơ quan chuyên môn về lao động phối hợp với công đoàn cùng cấp, cơ quan, tổ chức có liên quan trực tiếp gặp gỡ người sử dụng lao động và đại diện ban lãnh đạo tổ chức đại diện người lao động tại cơ sở để nghe ý kiến, hỗ trợ các bên tìm biện pháp giải quyết, đưa hoạt động sản xuất, kinh doanh trở lại bình thường.
Trường hợp phát hiện có hành vi vi phạm pháp luật thì lập biên bản, tiến hành xử lý hoặc kiến nghị cơ quan có thẩm quyền xử lý cá nhân, tổ chức đã thực hiện hành vi vi phạm pháp luật theo quy định của pháp luật.
Đối với các nội dung tranh chấp lao động thì tùy từng loại tranh chấp, hướng dẫn, hỗ trợ các bên tiến hành các thủ tục giải quyết tranh chấp lao động theo quy định của Bộ luật này.

**[139264:181]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 1. Những quy định chung về giải quyết tranh chấp lao động > Điều 181. Trách nhiệm của cơ quan, tổ chức trong giải quyết tranh chấp lao động
1. Cơ quan quản lý nhà nước về lao động có trách nhiệm phối hợp với tổ chức đại diện người lao động, tổ chức đại diện người sử dụng lao động hướng dẫn, hỗ trợ và giúp đỡ các bên trong giải quyết tranh chấp lao động.
2. Bộ Lao động - Thương binh và Xã hội tổ chức việc tập huấn, nâng cao năng lực chuyên môn của hòa giải viên lao động, trọng tài viên lao động trong giải quyết tranh chấp lao động.
3. Khi có yêu cầu, cơ quan chuyên môn về lao động thuộc Ủy ban nhân dân là đầu mối tiếp nhận yêu cầu giải quyết tranh chấp lao động và có trách nhiệm phân loại, hướng dẫn, hỗ trợ, giúp đỡ các bên trong giải quyết tranh chấp lao động.
Trong thời hạn 05 ngày làm việc, cơ quan tiếp nhận yêu cầu giải quyết tranh chấp lao động có trách nhiệm chuyển yêu cầu đến hòa giải viên lao động đối với trường hợp bắt buộc phải qua thủ tục hòa giải lao động, chuyển đến Hội đồng trọng tài trong trường hợp yêu cầu Hội đồng trọng tài giải quyết hoặc hướng dẫn gửi đến Tòa án để giải quyết.

**[152668:111]** Nghị định 145/2020/NĐ-CP > Chương XI. Giải quyết tranh chấp lao động > Mục 4. Hoãn, ngừng đình công và giải quyết quyền lợi của người lao động > Điều 111. Trình tự, thủ tục thực hiện ngừng đình công > Khoản 1–2
1. Khi xét thấy cuộc đình công thuộc các trường hợp quy định tại khoản 4 Điều 109 Nghị định này, Phòng Lao động - Thương binh và Xã hội phải báo cáo ngay Chủ tịch Ủy ban nhân dân cấp huyện về việc ngừng đình công.
Trong thời hạn 12 giờ kể từ khi nhận được báo cáo của Phòng Lao động - Thương binh và Xã hội, Chủ tịch Ủy ban nhân dân cấp huyện xem xét đề nghị Chủ tịch Ủy ban nhân dân cấp tỉnh quyết định ngừng đình công, đồng thời gửi Giám đốc Sở Lao động - Thương binh và Xã hội. Đề nghị ngừng đình công gửi Chủ tịch Ủy ban nhân dân cấp tỉnh gồm các nội dung cơ bản sau: Tên người sử dụng lao động nơi đang diễn ra đình công; tên tổ chức đại diện người lao động tổ chức và lãnh đạo đình công; địa điểm đình công; thời điểm bắt đầu đình công; phạm vi diễn ra đình công; số lượng người lao động đang tham gia đình công; yêu cầu của tổ chức đại diện người lao động; lý do ngừng đình công; kiến nghị về việc ngừng đình công và các biện pháp để thực hiện quyết định ngừng đình công của Chủ tịch Ủy ban nhân dân cấp tỉnh.
2. Trong thời hạn 12 giờ kể từ khi nhận được báo cáo của Chủ tịch Ủy ban nhân dân cấp huyện, Giám đốc Sở Lao động - Thương binh và Xã hội phải có ý kiến để Chủ tịch Ủy ban nhân dân cấp tỉnh xem xét quyết định ngừng đình công.

**[152668:112]** Nghị định 145/2020/NĐ-CP > Chương XI. Giải quyết tranh chấp lao động > Mục 4. Hoãn, ngừng đình công và giải quyết quyền lợi của người lao động > Điều 112. Giải quyết quyền lợi của người lao động khi hoãn, ngừng đình công
1. Trong thời gian thực hiện quyết định hoãn, ngừng đình công theo yêu cầu của Chủ tịch Ủy ban nhân dân cấp tỉnh, Sở Lao động - Thương binh và Xã hội, Phòng Lao động - Thương binh và Xã hội, phối hợp với Liên đoàn Lao động cấp tỉnh, cấp huyện, tổ chức đại diện người lao động tại cơ sở có quyền tổ chức và lãnh đạo đình công, người sử dụng lao động nơi bị hoãn, ngừng đình công và các cơ quan liên quan hỗ trợ các bên thương lượng, hòa giải để giải quyết quyền lợi của người lao động và các bất đồng khác liên quan.
2. Khi hết thời hạn hoãn, ngừng đình công theo quyết định của Chủ tịch Ủy ban nhân dân cấp tỉnh mà hai bên không thương lượng giải quyết được quyền lợi của người lao động và các bất đồng khác có liên quan thì tổ chức đại diện người lao động tại cơ sở có quyền tổ chức và lãnh đạo đình công có thể tiếp tục tổ chức đình công nhưng phải thông báo bằng văn bản cho người sử dụng lao động, Ủy ban nhân dân cấp huyện, Sở Lao động - Thương binh và Xã hội biết ít nhất là 05 ngày làm việc trước ngày bắt đầu tiếp tục đình công.

**[139264:210]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 5. Đình công > Điều 210. Quyết định hoãn, ngừng đình công
1. Khi xét thấy cuộc đình công có nguy cơ gây thiệt hại nghiêm trọng cho nền kinh tế quốc dân, lợi ích công cộng, đe dọa đến quốc phòng, an ninh, trật tự công cộng, sức khỏe của con người thì Chủ tịch Ủy ban nhân dân cấp tỉnh quyết định hoãn hoặc ngừng đình công.
2. Chính phủ quy định chi tiết việc hoãn, ngừng đình công và giải quyết quyền lợi của người lao động.

</details>

---

## t05 (single_hop)

**Câu hỏi:** Ai là người có thẩm quyền bổ nhiệm người làm nhiệm vụ hòa giải các mâu thuẫn về việc làm tại doanh nghiệp?

**Câu trả lời:**

Chủ tịch Ủy ban nhân dân cấp tỉnh là người có thẩm quyền bổ nhiệm hòa giải viên lao động để hòa giải tranh chấp lao động (tranh chấp về việc làm, quan hệ lao động) [139264:184:1], [152668:97:2:a].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:184]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 1. Những quy định chung về giải quyết tranh chấp lao động > Điều 184. Hòa giải viên lao động
1. Hòa giải viên lao động là người do Chủ tịch Ủy ban nhân dân cấp tỉnh bổ nhiệm để hòa giải tranh chấp lao động, tranh chấp về hợp đồng đào tạo nghề; hỗ trợ phát triển quan hệ lao động.
2. Chính phủ quy định tiêu chuẩn, trình tự, thủ tục bổ nhiệm, chế độ, điều kiện hoạt động và việc quản lý hòa giải viên lao động; thẩm quyền, trình tự, thủ tục cử hòa giải viên lao động.

**[152668:93]** Nghị định 145/2020/NĐ-CP > Chương XI. Giải quyết tranh chấp lao động > Mục 1. Hòa giải viên lao động > Điều 93. Trình tự và thủ tục bổ nhiệm hòa giải viên lao động > Khoản 2, điểm c–đ
2. Trình tự, thủ tục tuyển chọn, bổ nhiệm hòa giải viên lao động
c) Trong thời hạn 05 ngày làm việc kể từ ngày hết hạn nộp hồ sơ ghi trong thông báo tuyển chọn hòa giải viên lao động, Phòng Lao động - Thương binh và Xã hội có trách nhiệm rà soát người đủ tiêu chuẩn, tổng hợp, báo cáo Sở Lao động - Thương binh và Xã hội thẩm định;
d) Trong thời hạn 10 ngày làm việc kể từ ngày nhận được báo cáo của Phòng Lao động - Thương binh và Xã hội, Sở Lao động - Thương binh và Xã hội thẩm định các hồ sơ dự tuyển (kể cả các hồ sơ do Sở Lao động - Thương binh và Xã hội trực tiếp nhận), lựa chọn và lập danh sách vị trí bổ nhiệm của từng hòa giải viên lao động thuộc thẩm quyền quản lý của Sở Lao động - Thương binh và Xã hội và của Phòng Lao động - Thương binh và Xã hội, trình Chủ tịch Ủy ban nhân dân cấp tỉnh xem xét, bổ nhiệm;
đ) Trong thời hạn 05 ngày làm việc kể từ ngày nhận được đề nghị của Sở Lao động - Thương binh và Xã hội, Chủ tịch Ủy ban nhân dân cấp tỉnh xem xét, quyết định bổ nhiệm hòa giải viên lao động. Thời hạn bổ nhiệm hòa giải viên lao động tối đa không quá 05 năm.

**[152668:97]** Nghị định 145/2020/NĐ-CP > Chương XI. Giải quyết tranh chấp lao động > Mục 1. Hòa giải viên lao động > Điều 97. Quản lý hòa giải viên lao động > Khoản 2
2. Chủ tịch Ủy ban nhân dân cấp tỉnh:
a) Bổ nhiệm, bổ nhiệm lại, miễn nhiệm và quản lý hoạt động của hòa giải viên lao động trên địa bàn cấp tỉnh.
Đối với những tỉnh, thành phố trực thuộc trung ương có nhiều doanh nghiệp, lao động, phát sinh nhiều tranh chấp lao động có thể xem xét, bổ nhiệm một số hòa giải viên lao động chuyên trách thuộc Sở Lao động - Thương binh và Xã hội. Hòa giải viên lao động chuyên trách có nhiệm vụ tham gia giải quyết tranh chấp lao động, tranh chấp về hợp đồng đào tạo nghề, hỗ trợ phát triển quan hệ lao động và giúp Sở Lao động - Thương binh và Xã hội quản lý công tác hòa giải lao động trên địa bàn. Tiêu chuẩn tuyển chọn, bổ nhiệm, nhiệm vụ của hòa giải viên lao động chuyên trách thực hiện theo quy chế quản lý hòa giải viên lao động;
b) Ban hành quy chế quản lý hòa giải viên lao động, phân cấp quản lý hòa giải viên lao động thuộc Sở Lao động - Thương binh và Xã hội và Phòng Lao động - Thương binh và Xã hội;
c) Chỉ đạo việc xây dựng và thực hiện chế độ, chính sách, thi đua, khen thưởng đối với hòa giải viên lao động theo quy định.

**[152668:95]** Nghị định 145/2020/NĐ-CP > Chương XI. Giải quyết tranh chấp lao động > Mục 1. Hòa giải viên lao động > Điều 95. Thẩm quyền, trình tự, thủ tục cử hòa giải viên lao động > Khoản 1
1. Việc cử hòa giải viên lao động thực hiện nhiệm vụ hòa giải do Sở Lao động - Thương binh và Xã hội hoặc Phòng Lao động - Thương binh và Xã hội thực hiện theo phân cấp trong quy chế quản lý hòa giải viên lao động.

**[139264:191]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 3. Thẩm quyền và trình tự giải quyết tranh chấp lao động tập thể về quyền > Điều 191. Thẩm quyền giải quyết tranh chấp lao động tập thể về quyền
1. Cơ quan, tổ chức, cá nhân có thẩm quyền giải quyết tranh chấp lao động tập thể về quyền bao gồm:
a) Hòa giải viên lao động;
b) Hội đồng trọng tài lao động;
c) Tòa án nhân dân.
2. Tranh chấp lao động tập thể về quyền phải được giải quyết thông qua thủ tục hòa giải của hòa giải viên lao động trước khi yêu cầu Hội đồng trọng tài lao động hoặc Tòa án giải quyết.

</details>

---

## t07 (single_hop)

**Câu hỏi:** Công ty không chịu thực hiện quyết định giải quyết tranh chấp của Ban trọng tài lao động thì tôi có thể kiện ra Tòa án được không?

**Câu trả lời:**

Có, bạn có quyền yêu cầu Tòa án giải quyết trong trường hợp một trong các bên không thi hành quyết định giải quyết tranh chấp của Ban trọng tài lao động đối với:
- Tranh chấp lao động cá nhân [139264:189:5], [139264:219:4:e-1a].
- Tranh chấp lao động tập thể về quyền [139264:193:6], [139264:219:4:e-1c].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:189]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 2. Thẩm quyền và trình tự giải quyết tranh chấp lao động cá nhân > Điều 189. Giải quyết tranh chấp lao động cá nhân của Hội đồng trọng tài lao động
1. Trên cơ sở đồng thuận, các bên tranh chấp có quyền yêu cầu Hội đồng trọng tài lao động giải quyết tranh chấp trong trường hợp quy định tại khoản 7 Điều 188 của Bộ luật này. Khi yêu cầu Hội đồng trọng tài lao động giải quyết tranh chấp, các bên không được đồng thời yêu cầu Tòa án giải quyết, trừ trường hợp quy định tại khoản 4 Điều này.
2. Trong thời hạn 07 ngày làm việc kể từ ngày nhận được yêu cầu giải quyết tranh chấp theo quy định tại khoản 1 Điều này, Ban trọng tài lao động phải được thành lập để giải quyết tranh chấp.
3. Trong thời hạn 30 ngày kể từ ngày Ban trọng tài lao động được thành lập, Ban trọng tài lao động phải ra quyết định về việc giải quyết tranh chấp và gửi cho các bên tranh chấp.
4. Trường hợp hết thời hạn quy định tại khoản 2 Điều này mà Ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 Điều này mà Ban trọng tài lao động không ra quyết định giải quyết tranh chấp thì các bên có quyền yêu cầu Tòa án giải quyết.
5. Trường hợp một trong các bên không thi hành quyết định giải quyết tranh chấp của Ban trọng tài lao động thì các bên có quyền yêu cầu Tòa án giải quyết.

**[139264:193]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 3. Thẩm quyền và trình tự giải quyết tranh chấp lao động tập thể về quyền > Điều 193. Giải quyết tranh chấp lao động tập thể về quyền của Hội đồng trọng tài lao động > Khoản 4–6
4. Trường hợp các bên lựa chọn giải quyết tranh chấp thông qua Hội đồng trọng tài lao động theo quy định tại Điều này thì trong thời gian Hội đồng trọng tài lao động đang tiến hành giải quyết tranh chấp, các bên không được đồng thời yêu cầu Tòa án giải quyết.
5. Khi hết thời hạn quy định tại khoản 2 Điều này mà Ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 Điều này mà Ban trọng tài lao động không ra quyết định giải quyết tranh chấp thì các bên có quyền yêu cầu Tòa án giải quyết.
6. Trường hợp một trong các bên không thi hành quyết định giải quyết tranh chấp của Ban trọng tài lao động thì các bên có quyền yêu cầu Tòa án giải quyết.

**[139264:219]** Bộ luật Lao động 2019 > Chương XVII. Điều khoản thi hành > Điều 219. Sửa đổi, bổ sung một số điều của các luật có liên quan đến lao động > Khoản 4, điểm e–b
4. Điều kiện về tuổi hưởng lương hưu đối với một số trường hợp đặc biệt theo quy định của Chính phủ.”;
e) Giữa người lao động thuê lại với người sử dụng lao động thuê lại.
1a. Tranh chấp lao động cá nhân mà hai bên thỏa thuận lựa chọn Hội đồng trọng tài lao động giải quyết nhưng hết thời hạn theo quy định của pháp luật về lao động mà Ban trọng tài lao động không được thành lập, Ban trọng tài lao động không ra quyết định giải quyết tranh chấp hoặc một trong các bên không thi hành quyết định của Ban trọng tài lao động thì có quyền yêu cầu Tòa án giải quyết.
1b. Tranh chấp lao động tập thể về quyền theo quy định của pháp luật về lao động đã qua thủ tục hòa giải của hòa giải viên lao động mà hòa giải không thành, hết thời hạn hòa giải theo quy định của pháp luật về lao động mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện biên bản hòa giải thành thì có quyền yêu cầu Tòa án giải quyết.
1c. Tranh chấp lao động tập thể về quyền mà hai bên thỏa thuận lựa chọn Hội đồng trọng tài lao động giải quyết nhưng hết thời hạn theo quy định của pháp luật về lao động mà Ban trọng tài lao động không được thành lập, Ban trọng tài lao động không ra quyết định giải quyết tranh chấp hoặc một trong các bên không thi hành quyết định của Ban trọng tài lao động thì có quyền yêu cầu Tòa án giải quyết.”;
b) Bãi bỏ khoản 2 Điều 32.

**[139264:197]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 4. Thẩm quyền và trình tự giải quyết tranh chấp lao động tập thể về lợi ích > Điều 197. Giải quyết tranh chấp lao động tập thể về lợi ích của Hội đồng trọng tài lao động > Khoản 4
4. Khi các bên lựa chọn giải quyết tranh chấp thông qua Hội đồng trọng tài lao động theo quy định tại Điều này thì tổ chức đại diện người lao động không được tiến hành đình công trong thời gian Hội đồng trọng tài lao động đang tiến hành giải quyết tranh chấp.
Khi hết thời hạn quy định tại khoản 2 Điều này mà Ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 Điều này mà Ban trọng tài không ra quyết định giải quyết tranh chấp hoặc người sử dụng lao động là bên tranh chấp không thực hiện quyết định giải quyết tranh chấp của Ban trọng tài lao động thì tổ chức đại diện người lao động là bên tranh chấp có quyền tiến hành thủ tục quy định tại các điều 200, 201 và 202 của Bộ luật này để đình công.

**[152668:107]** Nghị định 145/2020/NĐ-CP > Chương XI. Giải quyết tranh chấp lao động > Mục 3. Danh mục nơi sử dụng lao động không được đình công và việc giải quyết tranh chấp lao động tại nơi sử dụng lao động không được đình công > Điều 107. Giải quyết tranh chấp lao động tập thể về lợi ích tại nơi sử dụng lao động không được đình công > Khoản 3
3. Giải quyết tranh chấp lao động tập thể về lợi ích của Hội đồng trọng tài lao động
a) Giải quyết tranh chấp lao động tập thể về lợi ích của Hội đồng trọng tài lao động thực hiện theo quy định tại các khoản 1, 2 và 3 Điều 197 của Bộ luật Lao động;
b) Trường hợp hết thời hạn quy định tại khoản 2 Điều 197 của Bộ luật Lao động mà Ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 Điều 197 của Bộ luật Lao động mà Ban trọng tài không ra quyết định giải quyết tranh chấp hoặc một trong hai bên không thực hiện quyết định giải quyết tranh chấp của Ban trọng tài lao động thì một trong các bên có quyền yêu cầu Chủ tịch Ủy ban nhân dân cấp tỉnh giải quyết vụ việc tranh chấp.
Trong thời gian Hội đồng trọng tài lao động giải quyết tranh chấp lao động tập thể về lợi ích, các bên không được đồng thời đề nghị Chủ tịch Ủy ban nhân dân cấp tỉnh giải quyết.

</details>

---

## t08 (single_hop)

**Câu hỏi:** Người tham gia bảo hiểm xã hội tự nguyện được hưởng những quyền lợi và chế độ nào?

**Câu trả lời:**

Dựa trên các văn bản được cung cấp, người tham gia bảo hiểm xã hội tự nguyện được hưởng các chế độ hưu trí [175027:98] và chế độ tử tuất [175027:114].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[175027:98]** Luật Bảo hiểm xã hội 2024 > Chương VI. Bảo hiểm xã hội tự nguyện > Mục 2. Chế độ hưu trí > Điều 98. Đối tượng và điều kiện hưởng lương hưu
Người tham gia bảo hiểm xã hội tự nguyện được hưởng lương hưu khi đủ tuổi nghỉ hưu theo quy định tại khoản 2 Điều 169 của Bộ luật Lao động và có thời gian đóng bảo hiểm xã hội từ đủ 15 năm trở lên.

**[175027:5]** Luật Bảo hiểm xã hội 2024 > Chương I. Những quy định chung > Điều 5. Nguyên tắc bảo hiểm xã hội > Khoản 1–4
1. Mức hưởng bảo hiểm xã hội bắt buộc và bảo hiểm xã hội tự nguyện được tính trên cơ sở mức đóng và thời gian đóng bảo hiểm xã hội; có chia sẻ giữa những người tham gia bảo hiểm xã hội theo quy định của Luật này.
2. Mức đóng bảo hiểm xã hội bắt buộc được tính trên cơ sở tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc. Mức đóng bảo hiểm xã hội tự nguyện được tính trên cơ sở thu nhập làm căn cứ đóng bảo hiểm xã hội tự nguyện do người tham gia lựa chọn.
3. Người vừa có thời gian đóng bảo hiểm xã hội bắt buộc vừa có thời gian đóng bảo hiểm xã hội tự nguyện được hưởng chế độ trợ cấp hằng tháng, chế độ hưu trí và chế độ tử tuất trên cơ sở thời gian đã đóng bảo hiểm xã hội bắt buộc và bảo hiểm xã hội tự nguyện. Thời gian đóng bảo hiểm xã hội đã được tính hưởng bảo hiểm xã hội một lần thì không được tính vào thời gian làm cơ sở tính hưởng chế độ bảo hiểm xã hội.
4. Quỹ bảo hiểm xã hội được quản lý tập trung, thống nhất, công khai, minh bạch; được sử dụng đúng mục đích và được hạch toán độc lập theo các quỹ thành phần, các nhóm đối tượng thực hiện chế độ tiền lương do Nhà nước quy định và chế độ tiền lương do người sử dụng lao động quyết định.

**[175027:105]** Luật Bảo hiểm xã hội 2024 > Chương VI. Bảo hiểm xã hội tự nguyện > Mục 2. Chế độ hưu trí > Điều 105. Hồ sơ đề nghị hưởng lương hưu đối với người tham gia bảo hiểm xã hội tự nguyện
Hồ sơ đề nghị hưởng lương hưu đối với người tham gia bảo hiểm xã hội tự nguyện bao gồm sổ bảo hiểm xã hội và văn bản đề nghị hưởng lương hưu.

**[175027:114]** Luật Bảo hiểm xã hội 2024 > Chương VI. Bảo hiểm xã hội tự nguyện > Mục 3. Chế độ tử tuất > Điều 114. Hình thức chi trả lương hưu và chế độ bảo hiểm xã hội tự nguyện
1. Thông qua tài khoản của người thụ hưởng mở tại ngân hàng thương mại, chi nhánh ngân hàng nước ngoài được thành lập và hoạt động tại Việt Nam.
2. Trực tiếp từ cơ quan bảo hiểm xã hội hoặc tổ chức dịch vụ được cơ quan bảo hiểm xã hội ủy quyền.

**[175027:141]** Luật Bảo hiểm xã hội 2024 > Chương XI. Điều khoản thi hành > Điều 141. Quy định chuyển tiếp > Khoản 9–11
9. Người tham gia bảo hiểm xã hội tự nguyện trước ngày 01 tháng 01 năm 2021 và đủ 20 năm đóng bảo hiểm xã hội tự nguyện trở lên thì được hưởng lương hưu khi đủ 60 tuổi đối với nam, đủ 55 tuổi đối với nữ, trừ trường hợp người lao động có nguyện vọng hưởng lương hưu theo quy định tại Điều 98 của Luật này.
10. Người lao động có từ đủ 15 năm đóng bảo hiểm xã hội trở lên và có văn bản của cơ quan bảo hiểm xã hội xác nhận về việc chờ đủ điều kiện về tuổi đời để hưởng lương hưu được quy định tại Nghị định số 12/CP ngày 26 tháng 01 năm 1995 được sửa đổi, bổ sung một số điều theo Nghị định số 01/2003/NĐ-CP ngày 09 tháng 01 năm 2003 của Chính phủ thì được hưởng lương hưu khi nam đủ 60 tuổi, nữ đủ 55 tuổi.
Cán bộ xã thuộc đối tượng điều chỉnh của Nghị định số 09/1998/NĐ-CP ngày 23 tháng 01 năm 1998 của Chính phủ đã có quyết định hoặc giấy chứng nhận chờ đủ điều kiện về tuổi đời để hưởng trợ cấp hằng tháng của cơ quan bảo hiểm xã hội thì được hưởng trợ cấp hằng tháng khi nam đủ 55 tuổi, nữ đủ 50 tuổi.
11. Đối tượng quy định tại điểm a, b, c, d, đ, g và i khoản 1 Điều 2 của Luật này đã tham gia bảo hiểm xã hội trước ngày Luật này có hiệu lực thi hành mà có thời gian đóng bảo hiểm xã hội bắt buộc từ đủ 20 năm trở lên thì mức lương hưu hằng tháng thấp nhất bằng mức tham chiếu.

</details>

---

## t10 (single_hop)

**Câu hỏi:** Công ty thuê lại lao động có được đối xử với nhân viên thuê lại kém hơn nhân viên chính thức không?

**Câu trả lời:**

Không. Bên thuê lại lao động không được phân biệt đối xử về điều kiện lao động đối với người lao động thuê lại so với người lao động của mình [139264:57:2].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:57]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 5. Cho thuê lại lao động > Điều 57. Quyền và nghĩa vụ của bên thuê lại lao động
1. Thông báo, hướng dẫn cho người lao động thuê lại biết nội quy lao động và các quy chế khác của mình.
2. Không được phân biệt đối xử về điều kiện lao động đối với người lao động thuê lại so với người lao động của mình.
3. Thỏa thuận với người lao động thuê lại về làm việc vào ban đêm, làm thêm giờ theo quy định của Bộ luật này.
4. Thỏa thuận với người lao động thuê lại và doanh nghiệp cho thuê lại lao động để tuyển dụng chính thức người lao động thuê lại làm việc cho mình trong trường hợp hợp đồng lao động của người lao động thuê lại với doanh nghiệp cho thuê lại lao động chưa chấm dứt.
5. Trả lại người lao động thuê lại không đáp ứng yêu cầu như đã thỏa thuận hoặc vi phạm kỷ luật lao động cho doanh nghiệp cho thuê lại lao động.
6. Cung cấp cho doanh nghiệp cho thuê lại lao động chứng cứ về hành vi vi phạm kỷ luật lao động của người lao động thuê lại để xem xét xử lý kỷ luật lao động.

**[152668:14]** Nghị định 145/2020/NĐ-CP > Chương IV. Cho thuê lại lao động > Mục 1. Quy định chung về cho thuê lại lao động > Điều 14. Người lao động thuê lại
Người lao động thuê lại là người lao động có năng lực hành vi dân sự đầy đủ, được doanh nghiệp cho thuê lại tuyển dụng và giao kết hợp đồng lao động, sau đó chuyển sang làm việc và chịu sự điều hành của bên thuê lại lao động.

**[152668:12]** Nghị định 145/2020/NĐ-CP > Chương IV. Cho thuê lại lao động > Mục 1. Quy định chung về cho thuê lại lao động > Điều 12. Doanh nghiệp cho thuê lại lao động
Doanh nghiệp cho thuê lại lao động là doanh nghiệp được thành lập theo quy định của Luật Doanh nghiệp, được cấp giấy phép hoạt động cho thuê lại lao động, có tuyển dụng, giao kết hợp đồng lao động với người lao động, sau đó chuyển người lao động sang làm việc và chịu sự điều hành của người sử dụng lao động khác mà vẫn duy trì quan hệ lao động với doanh nghiệp đã giao kết hợp đồng lao động (sau đây gọi là doanh nghiệp cho thuê lại).

**[139264:53]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 5. Cho thuê lại lao động > Điều 53. Nguyên tắc hoạt động cho thuê lại lao động
1. Thời hạn cho thuê lại lao động đối với người lao động tối đa là 12 tháng.
2. Bên thuê lại lao động được sử dụng lao động thuê lại trong trường hợp sau đây:
a) Đáp ứng tạm thời sự gia tăng đột ngột về nhu cầu sử dụng lao động trong khoảng thời gian nhất định;
b) Thay thế người lao động trong thời gian nghỉ thai sản, bị tai nạn lao động, bệnh nghề nghiệp hoặc phải thực hiện các nghĩa vụ công dân;
c) Có nhu cầu sử dụng lao động trình độ chuyên môn, kỹ thuật cao.
3. Bên thuê lại lao động không được sử dụng lao động thuê lại trong trường hợp sau đây:
a) Để thay thế người lao động đang trong thời gian thực hiện quyền đình công, giải quyết tranh chấp lao động;
b) Không có thỏa thuận cụ thể về trách nhiệm bồi thường tai nạn lao động, bệnh nghề nghiệp của người lao động thuê lại với doanh nghiệp cho thuê lại lao động;
c) Thay thế người lao động bị cho thôi việc do thay đổi cơ cấu, công nghệ, vì lý do kinh tế hoặc chia, tách, hợp nhất, sáp nhập.
4. Bên thuê lại lao động không được chuyển người lao động thuê lại cho người sử dụng lao động khác; không được sử dụng người lao động thuê lại được cung cấp bởi doanh nghiệp không có Giấy phép hoạt động cho thuê lại lao động.

**[152668:13]** Nghị định 145/2020/NĐ-CP > Chương IV. Cho thuê lại lao động > Mục 1. Quy định chung về cho thuê lại lao động > Điều 13. Bên thuê lại lao động
Bên thuê lại lao động là doanh nghiệp, cơ quan, tổ chức, hợp tác xã, hộ gia đình và cá nhân có năng lực hành vi dân sự đầy đủ, có sử dụng người lao động thuê lại để làm những công việc theo danh mục công việc được phép thuê lại lao động trong một thời gian nhất định.

</details>

---

## t12 (single_hop)

**Câu hỏi:** Tôi có tự do xin làm việc ở bất kỳ tỉnh thành nào mình muốn không?

**Câu trả lời:**

Người lao động có quyền tự do lựa chọn việc làm, làm việc cho bất kỳ người sử dụng lao động nào và ở bất kỳ nơi nào mà pháp luật không cấm [139264:10:1]. Người lao động cũng có quyền tự do lựa chọn nơi làm việc [179273:3:1], [139264:5:1:a]. Do đó, bạn có quyền tự do xin làm việc ở bất kỳ tỉnh thành nào mà pháp luật không cấm.

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:10]** Bộ luật Lao động 2019 > Chương II. Việc làm, tuyển dụng và quản lý lao động > Điều 10. Quyền làm việc của người lao động
1. Được tự do lựa chọn việc làm, làm việc cho bất kỳ người sử dụng lao động nào và ở bất kỳ nơi nào mà pháp luật không cấm.
2. Trực tiếp liên hệ với người sử dụng lao động hoặc thông qua tổ chức dịch vụ việc làm để tìm kiếm việc làm theo nguyện vọng, khả năng, trình độ nghề nghiệp và sức khỏe của mình.

**[139264:3]** Bộ luật Lao động 2019 > Chương I. Những quy định chung > Điều 3. Giải thích từ ngữ > Khoản 9
9. Quấy rối tình dục tại nơi làm việc là hành vi có tính chất tình dục của bất kỳ người nào đối với người khác tại nơi làm việc mà không được người đó mong muốn hoặc chấp nhận. Nơi làm việc là bất kỳ nơi nào mà người lao động thực tế làm việc theo thỏa thuận hoặc phân công của người sử dụng lao động.

**[139264:15]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 15. Nguyên tắc giao kết hợp đồng lao động
1. Tự nguyện, bình đẳng, thiện chí, hợp tác và trung thực.
2. Tự do giao kết hợp đồng lao động nhưng không được trái pháp luật, thỏa ước lao động tập thể và đạo đức xã hội.

**[179273:3]** Luật Việc làm 2025 > Chương I. Những quy định chung > Điều 3. Nguyên tắc về việc làm
1. Bảo đảm quyền làm việc, tự do lựa chọn việc làm và nơi làm việc.
2. Bình đẳng về cơ hội việc làm, tiền lương và thu nhập.
3. Bảo đảm làm việc trong điều kiện an toàn lao động, vệ sinh lao động.

**[139264:5]** Bộ luật Lao động 2019 > Chương I. Những quy định chung > Điều 5. Quyền và nghĩa vụ của người lao động > Khoản 1
1. Người lao động có các quyền sau đây:
a) Làm việc; tự do lựa chọn việc làm, nơi làm việc, nghề nghiệp, học nghề, nâng cao trình độ nghề nghiệp; không bị phân biệt đối xử, cưỡng bức lao động, quấy rối tình dục tại nơi làm việc;
b) Hưởng lương phù hợp với trình độ, kỹ năng nghề trên cơ sở thỏa thuận với người sử dụng lao động; được bảo hộ lao động, làm việc trong điều kiện bảo đảm về an toàn, vệ sinh lao động; nghỉ theo chế độ, nghỉ hằng năm có hưởng lương và được hưởng phúc lợi tập thể;
c) Thành lập, gia nhập, hoạt động trong tổ chức đại diện người lao động, tổ chức nghề nghiệp và tổ chức khác theo quy định của pháp luật; yêu cầu và tham gia đối thoại, thực hiện quy chế dân chủ, thương lượng tập thể với người sử dụng lao động và được tham vấn tại nơi làm việc để bảo vệ quyền và lợi ích hợp pháp, chính đáng của mình; tham gia quản lý theo nội quy của người sử dụng lao động;
d) Từ chối làm việc nếu có nguy cơ rõ ràng đe dọa trực tiếp đến tính mạng, sức khỏe trong quá trình thực hiện công việc;
đ) Đơn phương chấm dứt hợp đồng lao động;
e) Đình công;
g) Các quyền khác theo quy định của pháp luật.

</details>

---

## t14 (single_hop)

**Câu hỏi:** Công ty chưa đóng đủ tiền bảo hiểm xã hội thì khi tôi nghỉ việc có được chốt sổ hay giải quyết chế độ không?

**Câu trả lời:**

Trường hợp người sử dụng lao động chưa đóng đủ số tiền phải đóng bảo hiểm xã hội bắt buộc, khi bạn thôi việc, chấm dứt hợp đồng lao động:

- Cơ quan bảo hiểm xã hội sẽ xác nhận thời gian đóng bảo hiểm xã hội đến thời điểm đã đóng đối với trường hợp bạn thôi việc, chấm dứt hợp đồng lao động [178757:8].
- Sau khi thu hồi được số tiền phải đóng bảo hiểm xã hội bắt buộc, cơ quan bảo hiểm xã hội sẽ xác nhận bổ sung thời gian đóng bảo hiểm xã hội [178757:8].
- Đối với việc giải quyết chế độ bảo hiểm xã hội: Sẽ được giải quyết trên cơ sở thời gian đã đóng bảo hiểm xã hội đối với người đủ điều kiện hưởng chế độ; sau khi thu hồi được số tiền phải đóng sẽ thực hiện điều chỉnh lại mức hưởng [178757:8].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[178757:8]** Nghị định 158/2025/NĐ-CP (BHXH bắt buộc) > Chương II. ĐĂNG KÝ THAM GIA VÀ QUẢN LÝ THU, ĐÓNG BẢO HIỂM XÃ HỘI BẮT BUỘC Đăng ký tham gia và quản lý thu, đóng bảo hiểm xã hội bắt buộc được thực hiện theo quy định tại Chương IV của Luật Bảo hiểm xã hội và được quy định chi tiết như sau: > Điều 8. Truy thu, truy đóng bảo hiểm xã hội bắt buộc > Khoản 3
3. Người sử dụng lao động có trách nhiệm đóng đủ số tiền phải đóng bảo hiểm xã hội bắt buộc quy định tại khoản 1 Điều 40 và khoản 1 Điều 41 của Luật Bảo hiểm xã hội đối với người lao động đủ điều kiện hưởng bảo hiểm xã hội hoặc thôi việc, chấm dứt hợp đồng lao động, hợp đồng làm việc để kịp thời giải quyết chế độ bảo hiểm xã hội cho người lao động.
Trường hợp người sử dụng lao động chưa đóng đủ số tiền phải đóng bảo hiểm xã hội bắt buộc thì giải quyết chế độ bảo hiểm xã hội trên cơ sở thời gian đã đóng bảo hiểm xã hội đối với người lao động đủ điều kiện hưởng chế độ bảo hiểm xã hội, xác nhận thời gian đóng bảo hiểm xã hội đến thời điểm đã đóng bảo hiểm xã hội đối với trường hợp người lao động thôi việc, chấm dứt hợp đồng lao động, hợp đồng làm việc; sau khi thu hồi số tiền phải đóng bảo hiểm xã hội bắt buộc thì xác nhận bổ sung thời gian đóng bảo hiểm xã hội và thực hiện điều chỉnh lại mức hưởng chế độ bảo hiểm xã hội.

**[178757:37]** Nghị định 158/2025/NĐ-CP (BHXH bắt buộc) > Chương VI. Quy định chuyển tiếp > Điều 37. Giải quyết tính thời gian công tác đối với người lao động đi hợp tác lao động trước ngày 01 tháng 01 năm 1995 > Khoản 1
1. Đối với trường hợp người lao động đã nghỉ việc:
a) Người lao động nộp hồ sơ quy định tại Điều 36 của Nghị định này cho đơn vị quản lý cuối cùng nơi người lao động làm việc. Trường hợp đơn vị quản lý cuối cùng không còn tồn tại thì người lao động nộp hồ sơ cho cơ quan quản lý cấp trên trực tiếp;
b) Đơn vị quản lý cuối cùng của người lao động hoặc cơ quan quản lý cấp trên trực tiếp trong trường hợp đơn vị quản lý cuối cùng không còn tồn tại có trách nhiệm tiếp nhận hồ sơ và chuyển hồ sơ của người lao động kèm theo văn bản đề nghị gửi cơ quan bảo hiểm xã hội nơi đơn vị đóng bảo hiểm xã hội;
c) Cơ quan bảo hiểm xã hội có trách nhiệm tiếp nhận hồ sơ từ người sử dụng lao động hoặc người lao động để giải quyết ghi nhận thời gian đóng bảo hiểm xã hội cho người lao động trong thời hạn 15 ngày làm việc kể từ ngày nhận đủ hồ sơ theo quy định; trường hợp không giải quyết thì phải trả lời bằng văn bản và nêu rõ lý do.

**[175027:71]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 3. Chế độ hưu trí > Điều 71. Người lao động khi nghỉ việc mà chưa đủ điều kiện để hưởng lương hưu theo quy định tại Điều 64, Điều 65 của Luật này hoặc chưa hưởng bảo hiểm xã hội một lần theo quy định tại Điều 70 của Luật này hoặc chưa hưởng trợ cấp hằng tháng theo quy định tại Điều 23 của Luật này thì được bảo lưu thời gian đóng bảo hiểm xã hội
Người lao động khi nghỉ việc mà chưa đủ điều kiện để hưởng lương hưu theo quy định tại Điều 64, Điều 65 của Luật này hoặc chưa hưởng bảo hiểm xã hội một lần theo quy định tại Điều 70 của Luật này hoặc chưa hưởng trợ cấp hằng tháng theo quy định tại Điều 23 của Luật này thì được bảo lưu thời gian đóng bảo hiểm xã hội.

**[175027:79]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 3. Chế độ hưu trí > Điều 79. Giải quyết hưởng lương hưu, hưởng bảo hiểm xã hội một lần
1. Trong thời hạn 20 ngày trước thời điểm người lao động đủ điều kiện hưởng lương hưu, người sử dụng lao động nộp hồ sơ quy định tại Điều 77 của Luật này cho cơ quan bảo hiểm xã hội.
Trong thời hạn 20 ngày trước thời điểm đủ điều kiện hưởng lương hưu, người đang bảo lưu thời gian đóng bảo hiểm xã hội bắt buộc nộp hồ sơ quy định tại Điều 77 của Luật này cho cơ quan bảo hiểm xã hội.
2. Người lao động khi đủ điều kiện hưởng bảo hiểm xã hội một lần nộp hồ sơ quy định tại Điều 78 của Luật này cho cơ quan bảo hiểm xã hội.
3. Trong thời hạn 20 ngày, không bao gồm ngày nghỉ lễ, tết, kể từ ngày nhận đủ hồ sơ theo quy định đối với người đề nghị hưởng lương hưu hoặc trong thời hạn 07 ngày làm việc kể từ ngày nhận đủ hồ sơ theo quy định đối với người đề nghị hưởng bảo hiểm xã hội một lần, cơ quan bảo hiểm xã hội có trách nhiệm giải quyết; trường hợp không giải quyết thì phải trả lời bằng văn bản và nêu rõ lý do.

**[175027:141]** Luật Bảo hiểm xã hội 2024 > Chương XI. Điều khoản thi hành > Điều 141. Quy định chuyển tiếp > Khoản 12–15
12. Đối với số tiền bảo hiểm xã hội bắt buộc, bảo hiểm thất nghiệp mà người sử dụng lao động có trách nhiệm đóng theo quy định của Luật số 58/2014/QH13, Luật Việc làm số 38/2013/QH13 nhưng đến hết ngày 30 tháng 6 năm 2025 mà không đóng hoặc không đóng đầy đủ thì được xử lý theo quy định về chậm đóng, trốn đóng của Luật này.
13. Khi chưa bãi bỏ mức lương cơ sở thì mức tham chiếu quy định tại Luật này bằng mức lương cơ sở. Tại thời điểm mức lương cơ sở bị bãi bỏ thì mức tham chiếu không thấp hơn mức lương cơ sở đó.
14. Văn bản ủy quyền cho người khác nhận lương hưu, trợ cấp bảo hiểm xã hội và chế độ khác theo quy định của Luật số 58/2014/QH13 được tiếp tục thực hiện đến hết ngày 30 tháng 6 năm 2026.
15. Chính phủ quy định chi tiết Điều này./.

</details>

---

## t17 (single_hop)

**Câu hỏi:** Khi việc hòa giải tranh chấp lao động tập thể không thành công thì các bên có thể chọn cách nào tiếp theo?

**Câu trả lời:**

Tùy thuộc vào loại tranh chấp lao động tập thể (về quyền hay về lợi ích), các bên có các phương thức giải quyết tiếp theo như sau:

1. **Tranh chấp lao động tập thể về quyền:**
Khi hòa giải không thành hoặc hết thời hạn hòa giải mà hòa giải viên lao động không tiến hành hòa giải, các bên tranh chấp có quyền lựa chọn một trong các phương thức sau:
- Yêu cầu Hội đồng trọng tài lao động giải quyết [139264:192:2:a].
- Yêu cầu Tòa án giải quyết [139264:192:2:b].

2. **Tranh chấp lao động tập thể về lợi ích:**
Khi hòa giải không thành hoặc hết thời hạn hòa giải mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện thỏa thuận trong biên bản hòa giải thành, các bên có quyền lựa chọn:
- Yêu cầu Hội đồng trọng tài lao động giải quyết [139264:196:3:a], [152668:107:2:b].
- Tổ chức đại diện người lao động có quyền tiến hành thủ tục để đình công (áp dụng tại nơi sử dụng lao động được phép đình công) [139264:196:3:b].
- Riêng đối với nơi sử dụng lao động không được đình công, các bên có quyền yêu cầu Hội đồng trọng tài lao động hoặc Chủ tịch Ủy ban nhân dân cấp tỉnh giải quyết [152668:107:2:b].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:196]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 4. Thẩm quyền và trình tự giải quyết tranh chấp lao động tập thể về lợi ích > Điều 196. Trình tự, thủ tục giải quyết tranh chấp lao động tập thể về lợi ích
1. Trình tự, thủ tục hòa giải tranh chấp lao động tập thể về lợi ích được thực hiện theo quy định tại các khoản 2, 3, 4 và 5 Điều 188 của Bộ luật này.
2. Trường hợp hòa giải thành, biên bản hòa giải thành phải bao gồm đầy đủ nội dung các bên đã đạt được thỏa thuận, có chữ ký của các bên tranh chấp và hòa giải viên lao động. Biên bản hòa giải thành có giá trị pháp lý như thỏa ước lao động tập thể của doanh nghiệp.
3. Trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện thỏa thuận trong biên bản hòa giải thành thì các bên tranh chấp có quyền lựa chọn một trong các phương thức sau để giải quyết tranh chấp:
a) Yêu cầu Hội đồng trọng tài lao động giải quyết theo quy định tại Điều 197 của Bộ luật này;
b) Tổ chức đại diện người lao động có quyền tiến hành thủ tục quy định tại các điều 200, 201 và 202 của Bộ luật này để đình công.

**[139264:192]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 3. Thẩm quyền và trình tự giải quyết tranh chấp lao động tập thể về quyền > Điều 192. Trình tự, thủ tục giải quyết tranh chấp lao động tập thể về quyền
1. Trình tự, thủ tục hòa giải tranh chấp lao động tập thể về quyền được thực hiện theo quy định tại các khoản 2, 3, 4, 5 và 6 Điều 188 của Bộ luật này.
Đối với tranh chấp quy định tại điểm b và điểm c khoản 2 Điều 179 của Bộ luật này mà xác định có hành vi vi phạm pháp luật thì hòa giải viên lao động lập biên bản và chuyển hồ sơ, tài liệu đến cơ quan có thẩm quyền xem xét, xử lý theo quy định của pháp luật.
2. Trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải thì các bên tranh chấp có quyền lựa chọn một trong các phương thức sau để giải quyết tranh chấp:
a) Yêu cầu Hội đồng trọng tài lao động giải quyết theo quy định tại Điều 193 của Bộ luật này;
b) Yêu cầu Tòa án giải quyết.

**[139264:188]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 2. Thẩm quyền và trình tự giải quyết tranh chấp lao động cá nhân > Điều 188. Trình tự, thủ tục hòa giải tranh chấp lao động cá nhân của hòa giải viên lao động > Khoản 7
7. Trường hợp không bắt buộc phải qua thủ tục hòa giải quy định tại khoản 1 Điều này hoặc trường hợp hết thời hạn hòa giải quy định tại khoản 2 Điều này mà hòa giải viên lao động không tiến hành hòa giải hoặc trường hợp hòa giải không thành theo quy định tại khoản 4 Điều này thì các bên tranh chấp có quyền lựa chọn một trong các phương thức sau để giải quyết tranh chấp:
a) Yêu cầu Hội đồng trọng tài lao động giải quyết theo quy định tại Điều 189 của Bộ luật này;
b) Yêu cầu Tòa án giải quyết.

**[152668:107]** Nghị định 145/2020/NĐ-CP > Chương XI. Giải quyết tranh chấp lao động > Mục 3. Danh mục nơi sử dụng lao động không được đình công và việc giải quyết tranh chấp lao động tại nơi sử dụng lao động không được đình công > Điều 107. Giải quyết tranh chấp lao động tập thể về lợi ích tại nơi sử dụng lao động không được đình công > Khoản 1–2
1. Tranh chấp lao động tập thể về lợi ích phải được giải quyết thông qua thủ tục hòa giải của hòa giải viên lao động trước khi yêu cầu Hội đồng trọng tài lao động hoặc Chủ tịch Ủy ban nhân dân cấp tỉnh.
2. Giải quyết tranh chấp lao động tập thể về lợi ích của hòa giải viên lao động
a) Giải quyết tranh chấp lao động tập thể về lợi ích của hòa giải viên lao động được thực hiện theo quy định tại khoản 1 và khoản 2 Điều 196 của Bộ luật Lao động;
b) Trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật Lao động mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện thỏa thuận trong biên bản hòa giải thành thì các bên tranh chấp có quyền yêu cầu Hội đồng trọng tài lao động hoặc Chủ tịch Ủy ban nhân dân cấp tỉnh giải quyết.

**[139264:197]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 4. Thẩm quyền và trình tự giải quyết tranh chấp lao động tập thể về lợi ích > Điều 197. Giải quyết tranh chấp lao động tập thể về lợi ích của Hội đồng trọng tài lao động > Khoản 1–3
1. Trên cơ sở đồng thuận, các bên tranh chấp có quyền yêu cầu Hội đồng trọng tài lao động giải quyết tranh chấp trong trường hợp hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải hoặc một trong các bên không thực hiện thỏa thuận trong biên bản hòa giải thành.
2. Trong thời hạn 07 ngày làm việc kể từ ngày nhận được yêu cầu giải quyết tranh chấp theo quy định tại khoản 1 Điều này, Ban trọng tài lao động phải được thành lập để giải quyết tranh chấp.
3. Trong thời hạn 30 ngày kể từ ngày được thành lập, căn cứ vào quy định của pháp luật về lao động, thỏa ước lao động tập thể, nội quy lao động đã được đăng ký và các quy chế, thỏa thuận hợp pháp khác, Ban trọng tài lao động phải ra quyết định về việc giải quyết tranh chấp và gửi cho các bên tranh chấp.

</details>

---

## t18 (single_hop)

**Câu hỏi:** Khi nào thì nhân viên trong công ty mới được phép tổ chức đình công để bảo vệ quyền lợi?

**Câu trả lời:**

Tổ chức đại diện người lao động là bên tranh chấp lao động tập thể về lợi ích có quyền tiến hành thủ tục để đình công trong các trường hợp sau:

1. Hòa giải không thành hoặc hết thời hạn hòa giải quy định mà hòa giải viên lao động không tiến hành hòa giải [139264:199:1].
2. Ban trọng tài lao động không được thành lập, hoặc đã thành lập nhưng không ra quyết định giải quyết tranh chấp, hoặc người sử dụng lao động là bên tranh chấp không thực hiện quyết định giải quyết tranh chấp của Ban trọng tài lao động [139264:199:2], [139264:197:4].
3. Khi hết thời hạn hoãn, ngừng đình công theo quyết định của Chủ tịch Ủy ban nhân dân cấp tỉnh mà hai bên không thương lượng giải quyết được quyền lợi của người lao động và các bất đồng khác có liên quan (tổ chức đại diện người lao động tại cơ sở có quyền tiếp tục tổ chức đình công nhưng phải thông báo bằng văn bản cho người sử dụng lao động, Ủy ban nhân dân cấp huyện, Sở Lao động - Thương binh và Xã hội biết ít nhất là 05 ngày làm việc trước ngày bắt đầu tiếp tục đình công) [152668:112:2].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:199]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 5. Đình công > Điều 199. Trường hợp người lao động có quyền đình công
Tổ chức đại diện người lao động là bên tranh chấp lao động tập thể về lợi ích có quyền tiến hành thủ tục quy định tại các điều 200, 201 và 202 của Bộ luật này để đình công trong trường hợp sau đây:
1. Hòa giải không thành hoặc hết thời hạn hòa giải quy định tại khoản 2 Điều 188 của Bộ luật này mà hòa giải viên lao động không tiến hành hòa giải;
2. Ban trọng tài lao động không được thành lập hoặc thành lập nhưng không ra quyết định giải quyết tranh chấp hoặc người sử dụng lao động là bên tranh chấp không thực hiện quyết định giải quyết tranh chấp của Ban trọng tài lao động.

**[139264:3]** Bộ luật Lao động 2019 > Chương I. Những quy định chung > Điều 3. Giải thích từ ngữ > Khoản 1–4
Trong Bộ luật này, các từ ngữ dưới đây được hiểu như sau:
1. Người lao động là người làm việc cho người sử dụng lao động theo thỏa thuận, được trả lương và chịu sự quản lý, điều hành, giám sát của người sử dụng lao động.
Độ tuổi lao động tối thiểu của người lao động là đủ 15 tuổi, trừ trường hợp quy định tại Mục 1 Chương XI của Bộ luật này.
2. Người sử dụng lao động là doanh nghiệp, cơ quan, tổ chức, hợp tác xã, hộ gia đình, cá nhân có thuê mướn, sử dụng người lao động làm việc cho mình theo thỏa thuận; trường hợp người sử dụng lao động là cá nhân thì phải có năng lực hành vi dân sự đầy đủ.
3. Tổ chức đại diện người lao động tại cơ sở là tổ chức được thành lập trên cơ sở tự nguyện của người lao động tại một đơn vị sử dụng lao động nhằm mục đích bảo vệ quyền và lợi ích hợp pháp, chính đáng của người lao động trong quan hệ lao động thông qua thương lượng tập thể hoặc các hình thức khác theo quy định của pháp luật về lao động. Tổ chức đại diện người lao động tại cơ sở bao gồm công đoàn cơ sở và tổ chức của người lao động tại doanh nghiệp.
4. Tổ chức đại diện người sử dụng lao động là tổ chức được thành lập hợp pháp, đại diện và bảo vệ quyền, lợi ích hợp pháp của người sử dụng lao động trong quan hệ lao động.

**[139264:198]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 5. Đình công > Điều 198. Đình công
Đình công là sự ngừng việc tạm thời, tự nguyện và có tổ chức của người lao động nhằm đạt được yêu cầu trong quá trình giải quyết tranh chấp lao động và do tổ chức đại diện người lao động có quyền thương lượng tập thể là một bên tranh chấp lao động tập thể tổ chức và lãnh đạo.

**[139264:197]** Bộ luật Lao động 2019 > Chương XIV. Giải quyết tranh chấp lao động > Mục 4. Thẩm quyền và trình tự giải quyết tranh chấp lao động tập thể về lợi ích > Điều 197. Giải quyết tranh chấp lao động tập thể về lợi ích của Hội đồng trọng tài lao động > Khoản 4
4. Khi các bên lựa chọn giải quyết tranh chấp thông qua Hội đồng trọng tài lao động theo quy định tại Điều này thì tổ chức đại diện người lao động không được tiến hành đình công trong thời gian Hội đồng trọng tài lao động đang tiến hành giải quyết tranh chấp.
Khi hết thời hạn quy định tại khoản 2 Điều này mà Ban trọng tài lao động không được thành lập hoặc hết thời hạn quy định tại khoản 3 Điều này mà Ban trọng tài không ra quyết định giải quyết tranh chấp hoặc người sử dụng lao động là bên tranh chấp không thực hiện quyết định giải quyết tranh chấp của Ban trọng tài lao động thì tổ chức đại diện người lao động là bên tranh chấp có quyền tiến hành thủ tục quy định tại các điều 200, 201 và 202 của Bộ luật này để đình công.

**[152668:112]** Nghị định 145/2020/NĐ-CP > Chương XI. Giải quyết tranh chấp lao động > Mục 4. Hoãn, ngừng đình công và giải quyết quyền lợi của người lao động > Điều 112. Giải quyết quyền lợi của người lao động khi hoãn, ngừng đình công
1. Trong thời gian thực hiện quyết định hoãn, ngừng đình công theo yêu cầu của Chủ tịch Ủy ban nhân dân cấp tỉnh, Sở Lao động - Thương binh và Xã hội, Phòng Lao động - Thương binh và Xã hội, phối hợp với Liên đoàn Lao động cấp tỉnh, cấp huyện, tổ chức đại diện người lao động tại cơ sở có quyền tổ chức và lãnh đạo đình công, người sử dụng lao động nơi bị hoãn, ngừng đình công và các cơ quan liên quan hỗ trợ các bên thương lượng, hòa giải để giải quyết quyền lợi của người lao động và các bất đồng khác liên quan.
2. Khi hết thời hạn hoãn, ngừng đình công theo quyết định của Chủ tịch Ủy ban nhân dân cấp tỉnh mà hai bên không thương lượng giải quyết được quyền lợi của người lao động và các bất đồng khác có liên quan thì tổ chức đại diện người lao động tại cơ sở có quyền tổ chức và lãnh đạo đình công có thể tiếp tục tổ chức đình công nhưng phải thông báo bằng văn bản cho người sử dụng lao động, Ủy ban nhân dân cấp huyện, Sở Lao động - Thương binh và Xã hội biết ít nhất là 05 ngày làm việc trước ngày bắt đầu tiếp tục đình công.

</details>

---

## t19 (situation)

**Câu hỏi:** Công ty bắt tôi thử việc thêm một đợt nữa cho đúng vị trí cũ vì chưa đánh giá xong, như vậy có đúng luật không?

**Câu trả lời:**

Việc công ty bắt bạn thử việc thêm một đợt nữa cho cùng một vị trí là không đúng luật, vì thời gian thử việc chỉ được thực hiện một lần đối với một công việc [139264:25].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:25]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 25. Thời gian thử việc
Thời gian thử việc do hai bên thỏa thuận căn cứ vào tính chất và mức độ phức tạp của công việc nhưng chỉ được thử việc một lần đối với một công việc và bảo đảm điều kiện sau đây:
1. Không quá 180 ngày đối với công việc của người quản lý doanh nghiệp theo quy định của Luật Doanh nghiệp, Luật Quản lý, sử dụng vốn nhà nước đầu tư vào sản xuất, kinh doanh tại doanh nghiệp;
2. Không quá 60 ngày đối với công việc có chức danh nghề nghiệp cần trình độ chuyên môn, kỹ thuật từ cao đẳng trở lên;
3. Không quá 30 ngày đối với công việc có chức danh nghề nghiệp cần trình độ chuyên môn, kỹ thuật trung cấp, công nhân kỹ thuật, nhân viên nghiệp vụ;
4. Không quá 06 ngày làm việc đối với công việc khác.

**[139264:26]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 26. Tiền lương thử việc
Tiền lương của người lao động trong thời gian thử việc do hai bên thỏa thuận nhưng ít nhất phải bằng 85% mức lương của công việc đó.

**[139264:24]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 24. Thử việc
1. Người sử dụng lao động và người lao động có thể thỏa thuận nội dung thử việc ghi trong hợp đồng lao động hoặc thỏa thuận về thử việc bằng việc giao kết hợp đồng thử việc.
2. Nội dung chủ yếu của hợp đồng thử việc gồm thời gian thử việc và nội dung quy định tại các điểm a, b, c, đ, g và h khoản 1 Điều 21 của Bộ luật này.
3. Không áp dụng thử việc đối với người lao động giao kết hợp đồng lao động có thời hạn dưới 01 tháng.

**[139264:27]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 27. Kết thúc thời gian thử việc
1. Khi kết thúc thời gian thử việc, người sử dụng lao động phải thông báo kết quả thử việc cho người lao động.
Trường hợp thử việc đạt yêu cầu thì người sử dụng lao động tiếp tục thực hiện hợp đồng lao động đã giao kết đối với trường hợp thỏa thuận thử việc trong hợp đồng lao động hoặc phải giao kết hợp đồng lao động đối với trường hợp giao kết hợp đồng thử việc.
Trường hợp thử việc không đạt yêu cầu thì chấm dứt hợp đồng lao động đã giao kết hoặc hợp đồng thử việc.
2. Trong thời gian thử việc, mỗi bên có quyền hủy bỏ hợp đồng thử việc hoặc hợp đồng lao động đã giao kết mà không cần báo trước và không phải bồi thường.

**[139264:34]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 3. Chấm dứt hợp đồng lao động > Điều 34. Các trường hợp chấm dứt hợp đồng lao động > Khoản 10–13
10. Người sử dụng lao động đơn phương chấm dứt hợp đồng lao động theo quy định tại Điều 36 của Bộ luật này.
11. Người sử dụng lao động cho người lao động thôi việc theo quy định tại Điều 42 và Điều 43 của Bộ luật này.
12. Giấy phép lao động hết hiệu lực đối với người lao động là người nước ngoài làm việc tại Việt Nam theo quy định tại Điều 156 của Bộ luật này.
13. Trường hợp thỏa thuận nội dung thử việc ghi trong hợp đồng lao động mà thử việc không đạt yêu cầu hoặc một bên hủy bỏ thỏa thuận thử việc.

</details>

---

## t21 (situation)

**Câu hỏi:** Khi ký hợp đồng, công ty yêu cầu giữ bằng đại học bản gốc của tôi. Việc này có đúng luật không?

**Câu trả lời:**

Việc công ty yêu cầu giữ bản chính văn bằng (bằng đại học) của bạn là không đúng luật. 

Cụ thể:
- Người sử dụng lao động không được làm hành vi giữ bản chính văn bằng, chứng chỉ của người lao động khi giao kết, thực hiện hợp đồng lao động [139264:17:1].
- Hành vi giữ bản chính văn bằng của người lao động khi giao kết hoặc thực hiện hợp đồng lao động là hành vi vi phạm pháp luật và có thể bị phạt tiền từ 20.000.000 đồng đến 25.000.000 đồng đối với người sử dụng lao động [153913:9:2:a].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:17]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 17. Hành vi người sử dụng lao động không được làm khi giao kết, thực hiện hợp đồng lao động
1. Giữ bản chính giấy tờ tùy thân, văn bằng, chứng chỉ của người lao động.
2. Yêu cầu người lao động phải thực hiện biện pháp bảo đảm bằng tiền hoặc tài sản khác cho việc thực hiện hợp đồng lao động.
3. Buộc người lao động thực hiện hợp đồng lao động để trả nợ cho người sử dụng lao động.

**[139264:14]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 14. Hình thức hợp đồng lao động
1. Hợp đồng lao động phải được giao kết bằng văn bản và được làm thành 02 bản, người lao động giữ 01 bản, người sử dụng lao động giữ 01 bản, trừ trường hợp quy định tại khoản 2 Điều này.
Hợp đồng lao động được giao kết thông qua phương tiện điện tử dưới hình thức thông điệp dữ liệu theo quy định của pháp luật về giao dịch điện tử có giá trị như hợp đồng lao động bằng văn bản.
2. Hai bên có thể giao kết hợp đồng lao động bằng lời nói đối với hợp đồng có thời hạn dưới 01 tháng, trừ trường hợp quy định tại khoản 2 Điều 18, điểm a khoản 1 Điều 145 và khoản 1 Điều 162 của Bộ luật này.

**[139264:16]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 16. Nghĩa vụ cung cấp thông tin khi giao kết hợp đồng lao động
1. Người sử dụng lao động phải cung cấp thông tin trung thực cho người lao động về công việc, địa điểm làm việc, điều kiện làm việc, thời giờ làm việc, thời giờ nghỉ ngơi, an toàn, vệ sinh lao động, tiền lương, hình thức trả lương, bảo hiểm xã hội, bảo hiểm y tế, bảo hiểm thất nghiệp, quy định về bảo vệ bí mật kinh doanh, bảo vệ bí mật công nghệ và vấn đề khác liên quan trực tiếp đến việc giao kết hợp đồng lao động mà người lao động yêu cầu.
2. Người lao động phải cung cấp thông tin trung thực cho người sử dụng lao động về họ tên, ngày tháng năm sinh, giới tính, nơi cư trú, trình độ học vấn, trình độ kỹ năng nghề, xác nhận tình trạng sức khỏe và vấn đề khác liên quan trực tiếp đến việc giao kết hợp đồng lao động mà người sử dụng lao động yêu cầu.

**[139264:55]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 5. Cho thuê lại lao động > Điều 55. Hợp đồng cho thuê lại lao động
1. Doanh nghiệp cho thuê lại lao động và bên thuê lại lao động phải ký kết hợp đồng cho thuê lại lao động bằng văn bản và được làm thành 02 bản, mỗi bên giữ 01 bản.
2. Hợp đồng cho thuê lại lao động gồm các nội dung chủ yếu sau đây:
a) Địa điểm làm việc, vị trí việc làm cần sử dụng lao động thuê lại, nội dung cụ thể của công việc, yêu cầu cụ thể đối với người lao động thuê lại;
b) Thời hạn thuê lại lao động; thời gian bắt đầu làm việc của người lao động thuê lại;
c) Thời giờ làm việc, thời giờ nghỉ ngơi, điều kiện an toàn, vệ sinh lao động tại nơi làm việc;
d) Trách nhiệm bồi thường tai nạn lao động, bệnh nghề nghiệp;
đ) Nghĩa vụ của mỗi bên đối với người lao động.
3. Hợp đồng cho thuê lại lao động không được có những thỏa thuận về quyền, lợi ích của người lao động thấp hơn so với hợp đồng lao động mà doanh nghiệp cho thuê lại lao động đã ký với người lao động.

**[153913:9]** Nghị định 12/2022/NĐ-CP (xử phạt) > Chương II. Hành vi vi phạm, hình thức xử phạt và biện pháp khắc phục hậu quả đối với hành vi vi phạm trong lĩnh vực lao động > Điều 9. Vi phạm quy định về giao kết hợp đồng lao động > Khoản 2
2. Phạt tiền từ 20.000.000 đồng đến 25.000.000 đồng đối với người sử dụng lao động có một trong các hành vi sau đây:
a) Giữ bản chính giấy tờ tùy thân, văn bằng hoặc chứng chỉ của người lao động khi giao kết hoặc thực hiện hợp đồng lao động;
b) Buộc người lao động thực hiện biện pháp bảo đảm bằng tiền hoặc tài sản khác cho việc thực hiện hợp đồng lao động;
c) Giao kết hợp đồng lao động với người lao động từ đủ 15 tuổi đến dưới 18 tuổi mà không có sự đồng ý bằng văn bản của người đại diện theo pháp luật của người đó.

</details>

---

## t24 (situation)

**Câu hỏi:** Ngày nào công ty cũng bắt tôi làm 8 tiếng rồi làm thêm 5 tiếng nữa, có đúng luật không?

**Câu trả lời:**

Không đúng luật, vì:

1. Khi làm thêm vào ngày làm việc bình thường, tổng số giờ làm thêm không được quá 50% số giờ làm việc bình thường trong 01 ngày [139264:107:2:b], [152668:60:1].
2. Trường hợp áp dụng quy định thời giờ làm việc bình thường theo tuần thì tổng số giờ làm việc bình thường và số giờ làm thêm không quá 12 giờ trong 01 ngày [139264:107:2:b], [152668:60:2]. 

Nếu công ty bắt làm 8 tiếng bình thường và làm thêm 5 tiếng, tổng số giờ làm việc trong ngày là 13 tiếng (vượt quá mức tối đa 12 giờ trong 01 ngày).

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:108]** Bộ luật Lao động 2019 > Chương VII. Thời giờ làm việc, thời giờ nghỉ ngơi > Mục 1. Thời giờ làm việc > Điều 108. Làm thêm giờ trong trường hợp đặc biệt
Người sử dụng lao động có quyền yêu cầu người lao động làm thêm giờ vào bất kỳ ngày nào mà không bị giới hạn về số giờ làm thêm theo quy định tại Điều 107 của Bộ luật này và người lao động không được từ chối trong trường hợp sau đây:
1. Thực hiện lệnh động viên, huy động bảo đảm nhiệm vụ quốc phòng, an ninh theo quy định của pháp luật;
2. Thực hiện các công việc nhằm bảo vệ tính mạng con người, tài sản của cơ quan, tổ chức, cá nhân trong phòng ngừa, khắc phục hậu quả thiên tai, hỏa hoạn, dịch bệnh nguy hiểm và thảm họa, trừ trường hợp có nguy cơ ảnh hưởng đến tính mạng, sức khỏe của người lao động theo quy định của pháp luật về an toàn, vệ sinh lao động.

**[139264:98]** Bộ luật Lao động 2019 > Chương VI. Tiền lương > Điều 98. Tiền lương làm thêm giờ, làm việc vào ban đêm
1. Người lao động làm thêm giờ được trả lương tính theo đơn giá tiền lương hoặc tiền lương thực trả theo công việc đang làm như sau:
a) Vào ngày thường, ít nhất bằng 150%;
b) Vào ngày nghỉ hằng tuần, ít nhất bằng 200%;
c) Vào ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương, ít nhất bằng 300% chưa kể tiền lương ngày lễ, tết, ngày nghỉ có hưởng lương đối với người lao động hưởng lương ngày.
2. Người lao động làm việc vào ban đêm thì được trả thêm ít nhất bằng 30% tiền lương tính theo đơn giá tiền lương hoặc tiền lương thực trả theo công việc của ngày làm việc bình thường.
3. Người lao động làm thêm giờ vào ban đêm thì ngoài việc trả lương theo quy định tại khoản 1 và khoản 2 Điều này, người lao động còn được trả thêm 20% tiền lương tính theo đơn giá tiền lương hoặc tiền lương theo công việc làm vào ban ngày của ngày làm việc bình thường hoặc của ngày nghỉ hằng tuần hoặc của ngày nghỉ lễ, tết.
4. Chính phủ quy định chi tiết Điều này.

**[139264:107]** Bộ luật Lao động 2019 > Chương VII. Thời giờ làm việc, thời giờ nghỉ ngơi > Mục 1. Thời giờ làm việc > Điều 107. Làm thêm giờ > Khoản 1–2
1. Thời gian làm thêm giờ là khoảng thời gian làm việc ngoài thời giờ làm việc bình thường theo quy định của pháp luật, thỏa ước lao động tập thể hoặc nội quy lao động.
2. Người sử dụng lao động được sử dụng người lao động làm thêm giờ khi đáp ứng đầy đủ các yêu cầu sau đây:
a) Phải được sự đồng ý của người lao động;
b) Bảo đảm số giờ làm thêm của người lao động không quá 50% số giờ làm việc bình thường trong 01 ngày; trường hợp áp dụng quy định thời giờ làm việc bình thường theo tuần thì tổng số giờ làm việc bình thường và số giờ làm thêm không quá 12 giờ trong 01 ngày; không quá 40 giờ trong 01 tháng;
c) Bảo đảm số giờ làm thêm của người lao động không quá 200 giờ trong 01 năm, trừ trường hợp quy định tại khoản 3 Điều này.

**[152668:60]** Nghị định 145/2020/NĐ-CP > Chương VII. Thời giờ làm việc, thời giờ nghỉ ngơi > Điều 60. Giới hạn số giờ làm thêm
1. Tổng số giờ làm thêm không quá 50% số giờ làm việc bình thường trong 01 ngày khi làm thêm vào ngày làm việc bình thường, trừ trường hợp quy định tại khoản 2, khoản 3 Điều này.
2. Trường hợp áp dụng quy định thời giờ làm việc bình thường theo tuần thì tổng số giờ làm việc bình thường và số giờ làm thêm không quá 12 giờ trong 01 ngày.
3. Trường hợp làm việc không trọn thời gian quy định tại Điều 32 của Bộ luật Lao động thì tổng số giờ làm việc bình thường và số giờ làm thêm không quá 12 giờ trong 01 ngày.
4. Tổng số giờ làm thêm không quá 12 giờ trong một ngày, khi làm thêm vào ngày nghỉ lễ, tết và ngày nghỉ hàng tuần.
5. Thời giờ quy định tại các khoản 1 Điều 58 Nghị định này được giảm trừ khi tính tổng số giờ làm thêm trong tháng, trong năm để xác định việc tuân thủ quy định tại điểm b, điểm c khoản 2 Điều 107 của Bộ luật Lao động.

**[152668:55]** Nghị định 145/2020/NĐ-CP > Chương VI. Tiền lương > Mục 2. Hình thức trả lương và tiền lương làm thêm giờ, làm việc vào ban đêm > Điều 55. Tiền lương làm thêm giờ > Khoản 2–3
2. Đối với người lao động hưởng lương theo sản phẩm, được trả lương làm thêm giờ khi làm việc ngoài thời giờ làm việc bình thường để làm thêm số lượng, khối lượng sản phẩm ngoài số lượng, khối lượng sản phẩm theo định mức lao động theo thỏa thuận với người sử dụng lao động và được tính theo công thức sau:
Tiền lương làm thêm giờ
=
Đơn giá tiền lương sản phẩm của ngày làm việc bình thường
x
Mức ít nhất 150% hoặc 200% hoặc 300%
x
Số sản phẩm làm thêm
Trong đó:
Mức ít nhất bằng 150% so với đơn giá tiền lương sản phẩm của ngày làm việc bình thường, áp dụng đối với sản phẩm làm thêm vào ngày thường; mức ít nhất bằng 200% so với đơn giá tiền lương sản phẩm của ngày làm việc bình thường, áp dụng đối với sản phẩm làm thêm vào ngày nghỉ hằng tuần; mức ít nhất bằng 300% so với đơn giá tiền lương sản phẩm của ngày làm việc bình thường, áp dụng đối với sản phẩm làm thêm vào ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương.
3. Người lao động làm thêm giờ vào ngày lễ, tết trùng vào ngày nghỉ hằng tuần thì được trả lương làm thêm giờ vào ngày nghỉ lễ, tết. Trường hợp làm thêm giờ vào ngày nghỉ bù khi ngày lễ, tết trùng vào ngày nghỉ hằng tuần thì người lao động được trả lương làm thêm giờ vào ngày nghỉ hằng tuần.

</details>

---

## t28 (multi_hop)

**Câu hỏi:** Nghỉ thai sản hết 6 tháng tôi muốn nghỉ thêm không lương một thời gian có được không? Khi quay lại công ty có phải giữ việc cũ cho tôi không?

**Câu trả lời:**

- Hết thời gian nghỉ thai sản theo quy định, nếu có nhu cầu, lao động nữ có thể nghỉ thêm một thời gian không hưởng lương sau khi thỏa thuận với người sử dụng lao động [139264:139:3].
- Khi trở lại làm việc sau khi nghỉ hết thời gian thai sản, người lao động được bảo đảm việc làm cũ mà không bị cắt giảm tiền lương và quyền, lợi ích so với trước khi nghỉ [139264:140].
- Trường hợp việc làm cũ không còn, người sử dụng lao động phải bố trí việc làm khác cho người lao động với mức lương không thấp hơn mức lương trước khi nghỉ thai sản [139264:140].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:140]** Bộ luật Lao động 2019 > Chương X. Những quy định riêng đối với lao động nữ và bảo đảm bình đẳng giới > Điều 140. Bảo đảm việc làm cho lao động nghỉ thai sản
Lao động được bảo đảm việc làm cũ khi trở lại làm việc sau khi nghỉ hết thời gian theo quy định tại các khoản 1, 3 và 5 Điều 139 của Bộ luật này mà không bị cắt giảm tiền lương và quyền, lợi ích so với trước khi nghỉ thai sản; trường hợp việc làm cũ không còn thì người sử dụng lao động phải bố trí việc làm khác cho họ với mức lương không thấp hơn mức lương trước khi nghỉ thai sản.

**[139264:139]** Bộ luật Lao động 2019 > Chương X. Những quy định riêng đối với lao động nữ và bảo đảm bình đẳng giới > Điều 139. Nghỉ thai sản
1. Lao động nữ được nghỉ thai sản trước và sau khi sinh con là 06 tháng; thời gian nghỉ trước khi sinh không quá 02 tháng.
Trường hợp lao động nữ sinh đôi trở lên thì tính từ con thứ 02 trở đi, cứ mỗi con, người mẹ được nghỉ thêm 01 tháng.
2. Trong thời gian nghỉ thai sản, lao động nữ được hưởng chế độ thai sản theo quy định của pháp luật về bảo hiểm xã hội.
3. Hết thời gian nghỉ thai sản theo quy định tại khoản 1 Điều này, nếu có nhu cầu, lao động nữ có thể nghỉ thêm một thời gian không hưởng lương sau khi thỏa thuận với người sử dụng lao động.
4. Trước khi hết thời gian nghỉ thai sản theo quy định tại khoản 1 Điều này, lao động nữ có thể trở lại làm việc khi đã nghỉ ít nhất được 04 tháng nhưng người lao động phải báo trước, được người sử dụng lao động đồng ý và có xác nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền về việc đi làm sớm không có hại cho sức khỏe của người lao động. Trong trường hợp này, ngoài tiền lương của những ngày làm việc do người sử dụng lao động trả, lao động nữ vẫn tiếp tục được hưởng trợ cấp thai sản theo quy định của pháp luật về bảo hiểm xã hội.
5. Lao động nam khi vợ sinh con, người lao động nhận nuôi con nuôi dưới 06 tháng tuổi, lao động nữ mang thai hộ và người lao động là người mẹ nhờ mang thai hộ được nghỉ việc hưởng chế độ thai sản theo quy định của pháp luật về bảo hiểm xã hội.

**[139264:29]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 2. Thực hiện hợp đồng lao động > Điều 29. Chuyển người lao động làm công việc khác so với hợp đồng lao động > Khoản 3–4
3. Người lao động chuyển sang làm công việc khác so với hợp đồng lao động được trả lương theo công việc mới. Nếu tiền lương của công việc mới thấp hơn tiền lương của công việc cũ thì được giữ nguyên tiền lương của công việc cũ trong thời hạn 30 ngày làm việc. Tiền lương theo công việc mới ít nhất phải bằng 85% tiền lương của công việc cũ nhưng không thấp hơn mức lương tối thiểu.
4. Người lao động không đồng ý tạm thời làm công việc khác so với hợp đồng lao động quá 60 ngày làm việc cộng dồn trong 01 năm mà phải ngừng việc thì người sử dụng lao động phải trả lương ngừng việc theo quy định tại Điều 99 của Bộ luật này.

**[139264:53]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 5. Cho thuê lại lao động > Điều 53. Nguyên tắc hoạt động cho thuê lại lao động
1. Thời hạn cho thuê lại lao động đối với người lao động tối đa là 12 tháng.
2. Bên thuê lại lao động được sử dụng lao động thuê lại trong trường hợp sau đây:
a) Đáp ứng tạm thời sự gia tăng đột ngột về nhu cầu sử dụng lao động trong khoảng thời gian nhất định;
b) Thay thế người lao động trong thời gian nghỉ thai sản, bị tai nạn lao động, bệnh nghề nghiệp hoặc phải thực hiện các nghĩa vụ công dân;
c) Có nhu cầu sử dụng lao động trình độ chuyên môn, kỹ thuật cao.
3. Bên thuê lại lao động không được sử dụng lao động thuê lại trong trường hợp sau đây:
a) Để thay thế người lao động đang trong thời gian thực hiện quyền đình công, giải quyết tranh chấp lao động;
b) Không có thỏa thuận cụ thể về trách nhiệm bồi thường tai nạn lao động, bệnh nghề nghiệp của người lao động thuê lại với doanh nghiệp cho thuê lại lao động;
c) Thay thế người lao động bị cho thôi việc do thay đổi cơ cấu, công nghệ, vì lý do kinh tế hoặc chia, tách, hợp nhất, sáp nhập.
4. Bên thuê lại lao động không được chuyển người lao động thuê lại cho người sử dụng lao động khác; không được sử dụng người lao động thuê lại được cung cấp bởi doanh nghiệp không có Giấy phép hoạt động cho thuê lại lao động.

**[152668:65]** Nghị định 145/2020/NĐ-CP > Chương VII. Thời giờ làm việc, thời giờ nghỉ ngơi > Điều 65. Thời gian được coi là thời gian làm việc để tính số ngày nghỉ hằng năm của người lao động
1. Thời gian học nghề, tập nghề theo quy định tại Điều 61 của Bộ luật Lao động nếu sau khi hết thời gian học nghề, tập nghề mà người lao động làm việc cho người sử dụng lao động.
2. Thời gian thử việc nếu người lao động tiếp tục làm việc cho người sử dụng lao động sau khi hết thời gian thử việc.
3. Thời gian nghỉ việc riêng có hưởng lương theo khoản 1 Điều 115 của Bộ luật Lao động.
4. Thời gian nghỉ việc không hưởng lương nếu được người sử dụng lao động đồng ý nhưng cộng dồn không quá 01 tháng trong một năm.
5. Thời gian nghỉ do tai nạn lao động, bệnh nghề nghiệp nhưng cộng dồn không quá 6 tháng.
6. Thời gian nghỉ do ốm đau nhưng cộng dồn không quá 02 tháng trong một năm.
7. Thời gian nghỉ hưởng chế độ thai sản theo quy định của pháp luật về bảo hiểm xã hội.
8. Thời gian thực hiện các nhiệm vụ của tổ chức đại diện người lao động tại cơ sở mà được tính là thời gian làm việc theo quy định của pháp luật.
9. Thời gian phải ngừng việc, nghỉ việc không do lỗi của người lao động.
10. Thời gian nghỉ vì bị tạm đình chỉ công việc nhưng sau đó được kết luận là không vi phạm hoặc không bị xử lý kỷ luật lao động.

</details>

---

## t29 (multi_hop)

**Câu hỏi:** Tôi 65 tuổi, công ty ký với tôi hợp đồng 1 năm liên tiếp 3 lần. Tôi nghe nói hợp đồng xác định thời hạn chỉ được ký tối đa 2 lần, vậy công ty có sai không?

**Câu trả lời:**

Công ty không sai. Đối với người lao động cao tuổi, hai bên có thể thỏa thuận giao kết nhiều lần hợp đồng lao động xác định thời hạn [139264:149:1]. Trường hợp này được ngoại lệ không bị giới hạn số lần ký kết hợp đồng xác định thời hạn theo quy định chung [139264:20:2:c].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:149]** Bộ luật Lao động 2019 > Chương XI. Những quy định riêng đối với lao động chưa thành niên và một số lao động khác > Mục 2. Người lao động cao tuổi > Điều 149. Sử dụng người lao động cao tuổi
1. Khi sử dụng người lao động cao tuổi, hai bên có thể thỏa thuận giao kết nhiều lần hợp đồng lao động xác định thời hạn.
2. Khi người lao động cao tuổi đang hưởng lương hưu theo quy định của Luật Bảo hiểm xã hội mà làm việc theo hợp đồng lao động mới thì ngoài quyền lợi đang hưởng theo chế độ hưu trí, người lao động cao tuổi được hưởng tiền lương và các quyền lợi khác theo quy định của pháp luật, hợp đồng lao động.
3. Không được sử dụng người lao động cao tuổi làm nghề, công việc nặng nhọc, độc hại, nguy hiểm hoặc đặc biệt nặng nhọc, độc hại, nguy hiểm có ảnh hưởng xấu tới sức khỏe người lao động cao tuổi, trừ trường hợp bảo đảm các điều kiện làm việc an toàn.
4. Người sử dụng lao động có trách nhiệm quan tâm chăm sóc sức khỏe của người lao động cao tuổi tại nơi làm việc.

**[139264:20]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 20. Loại hợp đồng lao động > Khoản 2
2. Khi hợp đồng lao động quy định tại điểm b khoản 1 Điều này hết hạn mà người lao động vẫn tiếp tục làm việc thì thực hiện như sau:
a) Trong thời hạn 30 ngày kể từ ngày hợp đồng lao động hết hạn, hai bên phải ký kết hợp đồng lao động mới; trong thời gian chưa ký kết hợp đồng lao động mới thì quyền, nghĩa vụ và lợi ích của hai bên được thực hiện theo hợp đồng đã giao kết;
b) Nếu hết thời hạn 30 ngày kể từ ngày hợp đồng lao động hết hạn mà hai bên không ký kết hợp đồng lao động mới thì hợp đồng đã giao kết theo quy định tại điểm b khoản 1 Điều này trở thành hợp đồng lao động không xác định thời hạn;
c) Trường hợp hai bên ký kết hợp đồng lao động mới là hợp đồng lao động xác định thời hạn thì cũng chỉ được ký thêm 01 lần, sau đó nếu người lao động vẫn tiếp tục làm việc thì phải ký kết hợp đồng lao động không xác định thời hạn, trừ hợp đồng lao động đối với người được thuê làm giám đốc trong doanh nghiệp có vốn nhà nước và trường hợp quy định tại khoản 1 Điều 149, khoản 2 Điều 151 và khoản 4 Điều 177 của Bộ luật này.

**[139264:14]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 14. Hình thức hợp đồng lao động
1. Hợp đồng lao động phải được giao kết bằng văn bản và được làm thành 02 bản, người lao động giữ 01 bản, người sử dụng lao động giữ 01 bản, trừ trường hợp quy định tại khoản 2 Điều này.
Hợp đồng lao động được giao kết thông qua phương tiện điện tử dưới hình thức thông điệp dữ liệu theo quy định của pháp luật về giao dịch điện tử có giá trị như hợp đồng lao động bằng văn bản.
2. Hai bên có thể giao kết hợp đồng lao động bằng lời nói đối với hợp đồng có thời hạn dưới 01 tháng, trừ trường hợp quy định tại khoản 2 Điều 18, điểm a khoản 1 Điều 145 và khoản 1 Điều 162 của Bộ luật này.

**[139264:20]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 1. Giao kết hợp đồng lao động > Điều 20. Loại hợp đồng lao động > Khoản 1
1. Hợp đồng lao động phải được giao kết theo một trong các loại sau đây:
a) Hợp đồng lao động không xác định thời hạn là hợp đồng mà trong đó hai bên không xác định thời hạn, thời điểm chấm dứt hiệu lực của hợp đồng;
b) Hợp đồng lao động xác định thời hạn là hợp đồng mà trong đó hai bên xác định thời hạn, thời điểm chấm dứt hiệu lực của hợp đồng trong thời gian không quá 36 tháng kể từ thời điểm có hiệu lực của hợp đồng.

**[146696:3]** Thông tư 10/2020/TT-BLĐTBXH > Chương II. Nội dung của hợp đồng lao động > Điều 3. Nội dung chủ yếu của hợp đồng lao động > Khoản 4
4. Thời hạn của hợp đồng lao động: thời gian thực hiện hợp đồng lao động (số tháng hoặc số ngày), thời điểm bắt đầu và thời điểm kết thúc thực hiện hợp đồng lao động (đối với hợp đồng lao động xác định thời hạn); thời điểm bắt đầu thực hiện hợp đồng lao động (đối với hợp đồng lao động không xác định thời hạn).

</details>

---

## t34 (calculation)

**Câu hỏi:** Lương giờ của tôi là 50.000 đồng. Chủ nhật là ngày nghỉ hằng tuần, tôi làm thêm 8 tiếng ban ngày thì được trả ít nhất bao nhiêu?

**Câu trả lời:**

Để tính tiền lương làm thêm giờ vào ngày nghỉ hằng tuần (Chủ nhật) cho 8 tiếng ban ngày của bạn, các bước tính như sau:

1. Xác định mức lương làm thêm giờ vào ngày nghỉ hằng tuần đối với người lao động hưởng lương theo thời gian là ít nhất bằng 200% tiền lương giờ thực trả [152668:55].
2. Áp dụng công thức tính tiền lương làm thêm giờ:
   Tiền lương làm thêm giờ = Tiền lương giờ thực trả x Mức ít nhất (200%) x Số giờ làm thêm [152668:55].
3. Phép tính: 
   50.000 x 200% x 8 = 50.000 x 2 x 8 = 800.000 đồng.

Vậy bạn được trả ít nhất 800.000 đồng [152668:55].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:98]** Bộ luật Lao động 2019 > Chương VI. Tiền lương > Điều 98. Tiền lương làm thêm giờ, làm việc vào ban đêm
1. Người lao động làm thêm giờ được trả lương tính theo đơn giá tiền lương hoặc tiền lương thực trả theo công việc đang làm như sau:
a) Vào ngày thường, ít nhất bằng 150%;
b) Vào ngày nghỉ hằng tuần, ít nhất bằng 200%;
c) Vào ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương, ít nhất bằng 300% chưa kể tiền lương ngày lễ, tết, ngày nghỉ có hưởng lương đối với người lao động hưởng lương ngày.
2. Người lao động làm việc vào ban đêm thì được trả thêm ít nhất bằng 30% tiền lương tính theo đơn giá tiền lương hoặc tiền lương thực trả theo công việc của ngày làm việc bình thường.
3. Người lao động làm thêm giờ vào ban đêm thì ngoài việc trả lương theo quy định tại khoản 1 và khoản 2 Điều này, người lao động còn được trả thêm 20% tiền lương tính theo đơn giá tiền lương hoặc tiền lương theo công việc làm vào ban ngày của ngày làm việc bình thường hoặc của ngày nghỉ hằng tuần hoặc của ngày nghỉ lễ, tết.
4. Chính phủ quy định chi tiết Điều này.

**[152668:55]** Nghị định 145/2020/NĐ-CP > Chương VI. Tiền lương > Mục 2. Hình thức trả lương và tiền lương làm thêm giờ, làm việc vào ban đêm > Điều 55. Tiền lương làm thêm giờ > Khoản 1, điểm b
1. Đối với người lao động hưởng lương theo thời gian, được trả lương làm thêm giờ khi làm việc ngoài thời giờ làm việc bình thường do người sử dụng lao động quy định theo Điều 105 của Bộ luật Lao động và được tính theo công thức sau:
Tiền lương làm thêm giờ
=
Tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường
x
Mức ít nhất 150% hoặc 200% hoặc 300%
x
Số giờ làm thêm
Trong đó:
b) Mức ít nhất bằng 150% so với tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường, áp dụng đối với giờ làm thêm vào ngày thường; mức ít nhất bằng 200% so với tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường, áp dụng đối với giờ làm thêm vào ngày nghỉ hằng tuần; mức ít nhất bằng 300% so với tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường, áp dụng đối với giờ làm thêm vào ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương, chưa kể tiền lương của ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương đối với người lao động hưởng lương ngày.

**[152668:55]** Nghị định 145/2020/NĐ-CP > Chương VI. Tiền lương > Mục 2. Hình thức trả lương và tiền lương làm thêm giờ, làm việc vào ban đêm > Điều 55. Tiền lương làm thêm giờ > Khoản 2–3
2. Đối với người lao động hưởng lương theo sản phẩm, được trả lương làm thêm giờ khi làm việc ngoài thời giờ làm việc bình thường để làm thêm số lượng, khối lượng sản phẩm ngoài số lượng, khối lượng sản phẩm theo định mức lao động theo thỏa thuận với người sử dụng lao động và được tính theo công thức sau:
Tiền lương làm thêm giờ
=
Đơn giá tiền lương sản phẩm của ngày làm việc bình thường
x
Mức ít nhất 150% hoặc 200% hoặc 300%
x
Số sản phẩm làm thêm
Trong đó:
Mức ít nhất bằng 150% so với đơn giá tiền lương sản phẩm của ngày làm việc bình thường, áp dụng đối với sản phẩm làm thêm vào ngày thường; mức ít nhất bằng 200% so với đơn giá tiền lương sản phẩm của ngày làm việc bình thường, áp dụng đối với sản phẩm làm thêm vào ngày nghỉ hằng tuần; mức ít nhất bằng 300% so với đơn giá tiền lương sản phẩm của ngày làm việc bình thường, áp dụng đối với sản phẩm làm thêm vào ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương.
3. Người lao động làm thêm giờ vào ngày lễ, tết trùng vào ngày nghỉ hằng tuần thì được trả lương làm thêm giờ vào ngày nghỉ lễ, tết. Trường hợp làm thêm giờ vào ngày nghỉ bù khi ngày lễ, tết trùng vào ngày nghỉ hằng tuần thì người lao động được trả lương làm thêm giờ vào ngày nghỉ hằng tuần.

**[152668:54]** Nghị định 145/2020/NĐ-CP > Chương VI. Tiền lương > Mục 2. Hình thức trả lương và tiền lương làm thêm giờ, làm việc vào ban đêm > Điều 54. Hình thức trả lương > Khoản 1, điểm a
1. Căn cứ vào tính chất công việc và điều kiện sản xuất, kinh doanh, người sử dụng lao động và người lao động thỏa thuận trong hợp đồng lao động hình thức trả lương theo thời gian, theo sản phẩm và trả lương khoán như sau:
a) Tiền lương theo thời gian được trả cho người lao động hưởng lương theo thời gian, căn cứ vào thời gian làm việc theo tháng, tuần, ngày, giờ theo thỏa thuận trong hợp đồng lao động, cụ thể:
a1) Tiền lương tháng được trả cho một tháng làm việc;
a2) Tiền lương tuần được trả cho một tuần làm việc. Trường hợp hợp đồng lao động thỏa thuận tiền lương theo tháng thì tiền lương tuần được xác định bằng tiền lương tháng nhân với 12 tháng và chia cho 52 tuần;
a3) Tiền lương ngày được trả cho một ngày làm việc. Trường hợp hợp đồng lao động thỏa thuận tiền lương theo tháng thì tiền lương ngày được xác định bằng tiền lương tháng chia cho số ngày làm việc bình thường trong tháng theo quy định của pháp luật mà doanh nghiệp lựa chọn. Trường hợp hợp đồng lao động thỏa thuận tiền lương theo tuần thì tiền lương ngày được xác định bằng tiền lương tuần chia cho số ngày làm việc trong tuần theo thỏa thuận trong hợp đồng lao động;
a4) Tiền lương giờ được trả cho một giờ làm việc. Trường hợp hợp đồng lao động thỏa thuận tiền lương theo tháng hoặc theo tuần hoặc theo ngày thì tiền lương giờ được xác định bằng tiền lương ngày chia cho số giờ làm việc bình thường trong ngày theo quy định tại Điều 105 của Bộ luật Lao động.

**[152668:57]** Nghị định 145/2020/NĐ-CP > Chương VI. Tiền lương > Mục 2. Hình thức trả lương và tiền lương làm thêm giờ, làm việc vào ban đêm > Điều 57. Tiền lương làm thêm giờ vào ban đêm > Khoản 1
1. Đối với người lao động hưởng lương theo thời gian, tiền lương làm thêm giờ vào ban đêm được tính như sau:
Trong đó:
a) Tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường được xác định theo điểm a khoản 1 Điều 55 Nghị định này;
b) Tiền lương giờ vào ban ngày của ngày làm việc bình thường hoặc của ngày nghỉ hằng tuần hoặc của ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương được xác định như sau:
b1) Tiền lương giờ vào ban ngày của ngày làm việc bình thường, được tính ít nhất bằng 100% so với tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường đối với trường hợp người lao động không làm thêm giờ vào ban ngày của ngày đó (trước khi làm thêm giờ vào ban đêm); ít nhất bằng 150% so với tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường đối với trường hợp người lao động có làm thêm giờ vào ban ngày của ngày đó (trước khi làm thêm giờ vào ban đêm);
b2) Tiền lương giờ vào ban ngày của ngày nghỉ hằng tuần, được tính ít nhất bằng 200% so với tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường;
b3) Tiền lương giờ vào ban ngày của ngày nghỉ lễ, tết, ngày nghỉ có hưởng lương, được tính ít nhất bằng 300% so với tiền lương giờ thực trả của công việc đang làm vào ngày làm việc bình thường.

</details>

---

## t36 (calculation)

**Câu hỏi:** Công ty tôi ở vùng I, lương đóng bảo hiểm thất nghiệp bình quân 6 tháng cuối của tôi là 50 triệu. Mỗi tháng tôi được trợ cấp thất nghiệp bao nhiêu?

**Câu trả lời:**

- Mức hưởng trợ cấp thất nghiệp hằng tháng bằng 60% mức bình quân tiền lương tháng đóng bảo hiểm thất nghiệp của 06 tháng đã đóng bảo hiểm thất nghiệp gần nhất trước khi chấm dứt hợp đồng lao động [179273:39:1].
- Mức hưởng này tối đa không quá 05 lần mức lương tối thiểu tháng theo vùng do Chính phủ công bố được áp dụng tại tháng cuối cùng đóng bảo hiểm thất nghiệp [179273:39:1]. (Trích đoạn không cung cấp con số cụ thể của mức lương tối thiểu tháng theo vùng I nên không thể tính giới hạn tối đa này bằng số tiền cụ thể).

Bước tính theo mức 60%:
50.000.000 x 60% = 30.000.000 đồng [179273:39:1].

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[179273:39]** Luật Việc làm 2025 > Chương VII. Bảo hiểm thất nghiệp > Mục 4. Trợ cấp thất nghiệp > Điều 39. Mức hưởng, thời gian hưởng, thời điểm hưởng và hồ sơ, trình tự, thủ tục hưởng trợ cấp thất nghiệp
1. Mức hưởng trợ cấp thất nghiệp hằng tháng bằng 60% mức bình quân tiền lương tháng đóng bảo hiểm thất nghiệp của 06 tháng đã đóng bảo hiểm thất nghiệp gần nhất trước khi chấm dứt hợp đồng lao động, hợp đồng làm việc hoặc chấm dứt làm việc nhưng tối đa không quá 05 lần mức lương tối thiểu tháng theo vùng do Chính phủ công bố được áp dụng tại tháng cuối cùng đóng bảo hiểm thất nghiệp.
2. Thời gian hưởng trợ cấp thất nghiệp được tính theo số tháng đóng bảo hiểm thất nghiệp, cứ đóng đủ 12 tháng đến đủ 36 tháng thì được hưởng 03 tháng trợ cấp thất nghiệp, sau đó, cứ đóng đủ thêm 12 tháng thì được hưởng thêm 01 tháng trợ cấp thất nghiệp nhưng thời gian hưởng trợ cấp thất nghiệp tối đa 12 tháng.
3. Thời điểm hưởng trợ cấp thất nghiệp là ngày làm việc thứ 11 kể từ ngày nộp đủ hồ sơ hưởng trợ cấp thất nghiệp.
4. Người lao động đang hưởng trợ cấp thất nghiệp được hưởng chế độ bảo hiểm y tế theo quy định của pháp luật về bảo hiểm y tế, bao gồm thời gian tạm dừng hưởng trợ cấp thất nghiệp theo quy định tại khoản 2 Điều 41 của Luật này. Người đang hưởng trợ cấp thất nghiệp được cơ quan bảo hiểm xã hội đóng bảo hiểm y tế từ Quỹ bảo hiểm thất nghiệp.
5. Chính phủ quy định chi tiết khoản 1 và khoản 2 Điều này; quy định hồ sơ, trình tự, thủ tục hưởng trợ cấp thất nghiệp.

**[179273:34]** Luật Việc làm 2025 > Chương VII. Bảo hiểm thất nghiệp > Mục 2. Tham gia và đóng bảo hiểm thất nghiệp > Điều 34. Căn cứ đóng bảo hiểm thất nghiệp > Khoản 1–2
1. Tiền lương làm căn cứ đóng bảo hiểm thất nghiệp được quy định như sau:
a) Người lao động thuộc đối tượng thực hiện chế độ tiền lương do Nhà nước quy định thì tiền lương làm căn cứ đóng bảo hiểm thất nghiệp là tiền lương tháng theo chức vụ, chức danh, ngạch, bậc và các khoản phụ cấp chức vụ, phụ cấp thâm niên vượt khung, phụ cấp thâm niên nghề, hệ số chênh lệch bảo lưu lương (nếu có);
b) Người lao động thuộc đối tượng thực hiện chế độ tiền lương do người sử dụng lao động quyết định thì tiền lương làm căn cứ đóng bảo hiểm thất nghiệp là tiền lương tháng, bao gồm mức lương theo công việc hoặc chức danh, phụ cấp lương và các khoản bổ sung khác được thỏa thuận trả thường xuyên, ổn định trong mỗi kỳ trả lương. Trường hợp người lao động ngừng việc vẫn hưởng tiền lương tháng bằng hoặc cao hơn tiền lương làm căn cứ đóng bảo hiểm xã hội bắt buộc thấp nhất thì đóng theo tiền lương được hưởng trong thời gian ngừng việc.
2. Tiền lương làm căn cứ đóng bảo hiểm thất nghiệp cao nhất bằng 20 lần mức lương tối thiểu tháng theo vùng do Chính phủ công bố tại thời điểm đóng bảo hiểm thất nghiệp.

**[179273:33]** Luật Việc làm 2025 > Chương VII. Bảo hiểm thất nghiệp > Mục 2. Tham gia và đóng bảo hiểm thất nghiệp > Điều 33. Đóng bảo hiểm thất nghiệp > Khoản 1–3
1. Mức đóng và trách nhiệm đóng bảo hiểm thất nghiệp được quy định như sau:
a) Người lao động đóng tối đa bằng 1% tiền lương tháng;
b) Người sử dụng lao động đóng tối đa bằng 1% quỹ tiền lương tháng của những người lao động đang tham gia bảo hiểm thất nghiệp;
c) Nhà nước hỗ trợ tối đa 1% quỹ tiền lương tháng đóng bảo hiểm thất nghiệp của những người lao động đang tham gia bảo hiểm thất nghiệp và do ngân sách trung ương bảo đảm.
2. Hằng tháng, người sử dụng lao động đóng bảo hiểm thất nghiệp theo mức quy định tại điểm b khoản 1 Điều này và trích tiền lương của từng người lao động theo mức quy định tại điểm a khoản 1 Điều này để đóng cùng một lúc vào Quỹ bảo hiểm thất nghiệp. Đối với người lao động quy định tại điểm a khoản 1 Điều 31 của Luật này hưởng tiền lương theo sản phẩm, theo khoán tại doanh nghiệp, tổ hợp tác, hợp tác xã, liên hiệp hợp tác xã, hộ kinh doanh hoạt động trong lĩnh vực nông nghiệp, lâm nghiệp, ngư nghiệp, diêm nghiệp thì người sử dụng lao động đăng ký với cơ quan bảo hiểm xã hội và thực hiện đóng bảo hiểm thất nghiệp hằng tháng, 03 tháng hoặc 06 tháng một lần. Thời hạn đóng chậm nhất là ngày cuối cùng của tháng tiếp theo ngay sau chu kỳ đóng.
3. Thời điểm đóng bảo hiểm thất nghiệp của người sử dụng lao động và người lao động là thời điểm đóng bảo hiểm xã hội bắt buộc.

**[139264:47]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 3. Chấm dứt hợp đồng lao động > Điều 47. Trợ cấp mất việc làm
1. Người sử dụng lao động trả trợ cấp mất việc làm cho người lao động đã làm việc thường xuyên cho mình từ đủ 12 tháng trở lên mà bị mất việc làm theo quy định tại khoản 11 Điều 34 của Bộ luật này, cứ mỗi năm làm việc trả 01 tháng tiền lương nhưng ít nhất bằng 02 tháng tiền lương.
2. Thời gian làm việc để tính trợ cấp mất việc làm là tổng thời gian người lao động đã làm việc thực tế cho người sử dụng lao động trừ đi thời gian người lao động đã tham gia bảo hiểm thất nghiệp theo quy định của pháp luật về bảo hiểm thất nghiệp và thời gian làm việc đã được người sử dụng lao động chi trả trợ cấp thôi việc, trợ cấp mất việc làm.
3. Tiền lương để tính trợ cấp mất việc làm là tiền lương bình quân của 06 tháng liền kề theo hợp đồng lao động trước khi người lao động mất việc làm.
4. Chính phủ quy định chi tiết Điều này.

**[139264:46]** Bộ luật Lao động 2019 > Chương III. Hợp đồng lao động > Mục 3. Chấm dứt hợp đồng lao động > Điều 46. Trợ cấp thôi việc
1. Khi hợp đồng lao động chấm dứt theo quy định tại các khoản 1, 2, 3, 4, 6, 7, 9 và 10 Điều 34 của Bộ luật này thì người sử dụng lao động có trách nhiệm trả trợ cấp thôi việc cho người lao động đã làm việc thường xuyên cho mình từ đủ 12 tháng trở lên, mỗi năm làm việc được trợ cấp một nửa tháng tiền lương, trừ trường hợp đủ điều kiện hưởng lương hưu theo quy định của pháp luật về bảo hiểm xã hội và trường hợp quy định tại điểm e khoản 1 Điều 36 của Bộ luật này.
2. Thời gian làm việc để tính trợ cấp thôi việc là tổng thời gian người lao động đã làm việc thực tế cho người sử dụng lao động trừ đi thời gian người lao động đã tham gia bảo hiểm thất nghiệp theo quy định của pháp luật về bảo hiểm thất nghiệp và thời gian làm việc đã được người sử dụng lao động chi trả trợ cấp thôi việc, trợ cấp mất việc làm.
3. Tiền lương để tính trợ cấp thôi việc là tiền lương bình quân của 06 tháng liền kề theo hợp đồng lao động trước khi người lao động thôi việc.
4. Chính phủ quy định chi tiết Điều này.

</details>

---

## t42 (no_diacritics)

**Câu hỏi:** nghi phep nam duoc may ngay neu lam o cty 11 nam

**Câu trả lời:**

Số ngày nghỉ hằng năm khi làm việc ở công ty 11 năm được xác định như sau:

1. Số ngày nghỉ hằng năm cơ bản khi làm việc đủ 12 tháng tùy theo điều kiện làm việc:
- 12 ngày làm việc đối với điều kiện bình thường [139264:113:1:a].
- 14 ngày làm việc đối với người lao động chưa thành niên, lao động là người khuyết tật, người làm nghề, công việc nặng nhọc, độc hại, nguy hiểm [139264:113:1:b].
- 16 ngày làm việc đối với người làm nghề, công việc đặc biệt nặng nhọc, độc hại, nguy hiểm [139264:113:1:c].

2. Số ngày nghỉ hằng năm được tăng thêm theo thâm niên: Cứ đủ 05 năm làm việc thì số ngày nghỉ hằng năm được tăng thêm tương ứng 01 ngày [139264:114]. Với thâm niên 11 năm, số ngày nghỉ được tăng thêm là 2 ngày (tính cho 2 mốc 5 năm).

Như vậy, tổng số ngày nghỉ hằng năm (đã cộng thâm niên) sẽ là:
- Điều kiện bình thường: 12 + 2 = 14 ngày.
- Người lao động chưa thành niên, khuyết tật, làm nghề nặng nhọc, độc hại, nguy hiểm: 14 + 2 = 16 ngày.
- Người làm nghề, công việc đặc biệt nặng nhọc, độc hại, nguy hiểm: 16 + 2 = 18 ngày.

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:114]** Bộ luật Lao động 2019 > Chương VII. Thời giờ làm việc, thời giờ nghỉ ngơi > Mục 2. Thời giờ nghỉ ngơi > Điều 114. Ngày nghỉ hằng năm tăng thêm theo thâm niên làm việc
Cứ đủ 05 năm làm việc cho một người sử dụng lao động thì số ngày nghỉ hằng năm của người lao động theo quy định tại khoản 1 Điều 113 của Bộ luật này được tăng thêm tương ứng 01 ngày.

**[139264:112]** Bộ luật Lao động 2019 > Chương VII. Thời giờ làm việc, thời giờ nghỉ ngơi > Mục 2. Thời giờ nghỉ ngơi > Điều 112. Nghỉ lễ, tết
1. Người lao động được nghỉ làm việc, hưởng nguyên lương trong những ngày lễ, tết sau đây:
a) Tết Dương lịch: 01 ngày (ngày 01 tháng 01 dương lịch);
b) Tết Âm lịch: 05 ngày;
c) Ngày Chiến thắng: 01 ngày (ngày 30 tháng 4 dương lịch);
d) Ngày Quốc tế lao động: 01 ngày (ngày 01 tháng 5 dương lịch);
đ) Quốc khánh: 02 ngày (ngày 02 tháng 9 dương lịch và 01 ngày liền kề trước hoặc sau);
e) Ngày Giỗ Tổ Hùng Vương: 01 ngày (ngày 10 tháng 3 âm lịch).
2. Lao động là người nước ngoài làm việc tại Việt Nam ngoài các ngày nghỉ theo quy định tại khoản 1 Điều này còn được nghỉ thêm 01 ngày Tết cổ truyền dân tộc và 01 ngày Quốc khánh của nước họ.
3. Hằng năm, căn cứ vào điều kiện thực tế, Thủ tướng Chính phủ quyết định cụ thể ngày nghỉ quy định tại điểm b và điểm đ khoản 1 Điều này.

**[139264:113]** Bộ luật Lao động 2019 > Chương VII. Thời giờ làm việc, thời giờ nghỉ ngơi > Mục 2. Thời giờ nghỉ ngơi > Điều 113. Nghỉ hằng năm > Khoản 1–5
1. Người lao động làm việc đủ 12 tháng cho một người sử dụng lao động thì được nghỉ hằng năm, hưởng nguyên lương theo hợp đồng lao động như sau:
a) 12 ngày làm việc đối với người làm công việc trong điều kiện bình thường;
b) 14 ngày làm việc đối với người lao động chưa thành niên, lao động là người khuyết tật, người làm nghề, công việc nặng nhọc, độc hại, nguy hiểm;
c) 16 ngày làm việc đối với người làm nghề, công việc đặc biệt nặng nhọc, độc hại, nguy hiểm.
2. Người lao động làm việc chưa đủ 12 tháng cho một người sử dụng lao động thì số ngày nghỉ hằng năm theo tỷ lệ tương ứng với số tháng làm việc.
3. Trường hợp do thôi việc, bị mất việc làm mà chưa nghỉ hằng năm hoặc chưa nghỉ hết số ngày nghỉ hằng năm thì được người sử dụng lao động thanh toán tiền lương cho những ngày chưa nghỉ.
4. Người sử dụng lao động có trách nhiệm quy định lịch nghỉ hằng năm sau khi tham khảo ý kiến của người lao động và phải thông báo trước cho người lao động biết. Người lao động có thể thỏa thuận với người sử dụng lao động để nghỉ hằng năm thành nhiều lần hoặc nghỉ gộp tối đa 03 năm một lần.
5. Khi nghỉ hằng năm mà chưa đến kỳ trả lương, người lao động được tạm ứng tiền lương theo quy định tại khoản 3 Điều 101 của Bộ luật này.

**[139264:101]** Bộ luật Lao động 2019 > Chương VI. Tiền lương > Điều 101. Tạm ứng tiền lương
1. Người lao động được tạm ứng tiền lương theo điều kiện do hai bên thỏa thuận và không bị tính lãi.
2. Người sử dụng lao động phải cho người lao động tạm ứng tiền lương tương ứng với số ngày người lao động tạm thời nghỉ việc để thực hiện nghĩa vụ công dân từ 01 tuần trở lên nhưng tối đa không quá 01 tháng tiền lương theo hợp đồng lao động và người lao động phải hoàn trả số tiền đã tạm ứng.
Người lao động nhập ngũ theo quy định của Luật Nghĩa vụ quân sự thì không được tạm ứng tiền lương.
3. Khi nghỉ hằng năm, người lao động được tạm ứng một khoản tiền ít nhất bằng tiền lương của những ngày nghỉ.

**[139264:113]** Bộ luật Lao động 2019 > Chương VII. Thời giờ làm việc, thời giờ nghỉ ngơi > Mục 2. Thời giờ nghỉ ngơi > Điều 113. Nghỉ hằng năm > Khoản 6–7
6. Khi nghỉ hằng năm, nếu người lao động đi bằng các phương tiện đường bộ, đường sắt, đường thủy mà số ngày đi đường cả đi và về trên 02 ngày thì từ ngày thứ 03 trở đi được tính thêm thời gian đi đường ngoài ngày nghỉ hằng năm và chỉ được tính cho 01 lần nghỉ trong năm.
7. Chính phủ quy định chi tiết điều này.

</details>

---

## t44 (no_diacritics)

**Câu hỏi:** sinh doi thi duoc nghi thai san may thang

**Câu trả lời:**

Theo quy định, trường hợp lao động nữ sinh đôi thì được nghỉ thai sản thêm 01 tháng tính từ con thứ hai trở đi [139264:139:1]. Như vậy, tổng thời gian nghỉ thai sản khi sinh đôi là 07 tháng.

<details><summary>Trích đoạn đưa cho LLM (5)</summary>

**[139264:139]** Bộ luật Lao động 2019 > Chương X. Những quy định riêng đối với lao động nữ và bảo đảm bình đẳng giới > Điều 139. Nghỉ thai sản
1. Lao động nữ được nghỉ thai sản trước và sau khi sinh con là 06 tháng; thời gian nghỉ trước khi sinh không quá 02 tháng.
Trường hợp lao động nữ sinh đôi trở lên thì tính từ con thứ 02 trở đi, cứ mỗi con, người mẹ được nghỉ thêm 01 tháng.
2. Trong thời gian nghỉ thai sản, lao động nữ được hưởng chế độ thai sản theo quy định của pháp luật về bảo hiểm xã hội.
3. Hết thời gian nghỉ thai sản theo quy định tại khoản 1 Điều này, nếu có nhu cầu, lao động nữ có thể nghỉ thêm một thời gian không hưởng lương sau khi thỏa thuận với người sử dụng lao động.
4. Trước khi hết thời gian nghỉ thai sản theo quy định tại khoản 1 Điều này, lao động nữ có thể trở lại làm việc khi đã nghỉ ít nhất được 04 tháng nhưng người lao động phải báo trước, được người sử dụng lao động đồng ý và có xác nhận của cơ sở khám bệnh, chữa bệnh có thẩm quyền về việc đi làm sớm không có hại cho sức khỏe của người lao động. Trong trường hợp này, ngoài tiền lương của những ngày làm việc do người sử dụng lao động trả, lao động nữ vẫn tiếp tục được hưởng trợ cấp thai sản theo quy định của pháp luật về bảo hiểm xã hội.
5. Lao động nam khi vợ sinh con, người lao động nhận nuôi con nuôi dưới 06 tháng tuổi, lao động nữ mang thai hộ và người lao động là người mẹ nhờ mang thai hộ được nghỉ việc hưởng chế độ thai sản theo quy định của pháp luật về bảo hiểm xã hội.

**[175027:55]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 2. Chế độ thai sản > Điều 55. Lao động nữ nhờ mang thai hộ đã đóng bảo hiểm xã hội bắt buộc từ đủ 06 tháng trở lên trong thời gian 12 tháng tính đến thời điểm nhận con thì được hưởng chế độ thai sản như sau:
Lao động nữ nhờ mang thai hộ đã đóng bảo hiểm xã hội bắt buộc từ đủ 06 tháng trở lên trong thời gian 12 tháng tính đến thời điểm nhận con thì được hưởng chế độ thai sản như sau:
1. Được nghỉ việc hưởng chế độ thai sản từ thời điểm nhận con cho đến khi con đủ 06 tháng tuổi.
Trường hợp sinh đôi trở lên thì được nghỉ thêm 01 tháng cho mỗi con tính từ con thứ hai trở đi. Trường hợp lao động nữ nhờ mang thai hộ không nghỉ việc thì ngoài tiền lương còn được hưởng trợ cấp thai sản theo quy định;
2. Trường hợp lao động nữ nhờ mang thai hộ chết hoặc được cơ sở khám bệnh, chữa bệnh xác nhận không đủ sức khỏe để chăm sóc con khi con chưa đủ 06 tháng tuổi thì người chồng của lao động nữ nhờ mang thai hộ hoặc người trực tiếp nuôi dưỡng được nghỉ việc hưởng chế độ thai sản để chăm sóc con đối với thời gian còn lại của lao động nữ nhờ mang thai hộ theo quy định tại khoản 1 Điều này.
Trường hợp người chồng của lao động nữ nhờ mang thai hộ hoặc người trực tiếp nuôi dưỡng đang tham gia bảo hiểm xã hội bắt buộc mà không nghỉ việc thì ngoài tiền lương còn được hưởng trợ cấp thai sản đối với thời gian còn lại của lao động nữ nhờ mang thai hộ theo quy định tại khoản 1 Điều này.

**[175027:53]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 2. Chế độ thai sản > Điều 53. Thời gian nghỉ việc hưởng chế độ thai sản khi sinh con > Khoản 1–2
1. Thời gian nghỉ việc hưởng chế độ thai sản của lao động nữ khi sinh con được thực hiện theo quy định tại khoản 1 Điều 139 của Bộ luật Lao động.
Trường hợp lao động nữ trở lại làm việc trước khi hết thời gian nghỉ việc hưởng chế độ thai sản khi sinh con theo quy định tại khoản 4 Điều 139 của Bộ luật Lao động thì được hưởng tiền lương của những ngày làm việc do người sử dụng lao động trả và tiếp tục được hưởng trợ cấp thai sản theo mức quy định tại Điều 59 của Luật này; người sử dụng lao động và người lao động có trách nhiệm đóng bảo hiểm xã hội bắt buộc cho thời gian người lao động trở lại làm việc.
2. Lao động nam đang tham gia bảo hiểm xã hội bắt buộc khi vợ sinh con được nghỉ việc hưởng chế độ thai sản với thời gian như sau:
a) 05 ngày làm việc;
b) 07 ngày làm việc khi vợ sinh con phải phẫu thuật hoặc sinh con dưới 32 tuần tuổi;
c) Trường hợp vợ sinh đôi thì được nghỉ 10 ngày làm việc. Trường hợp sinh ba trở lên thì được nghỉ thêm 03 ngày làm việc cho mỗi con tính từ con thứ ba trở đi;
d) Trường hợp vợ sinh đôi phải phẫu thuật thì được nghỉ 14 ngày làm việc. Trường hợp sinh ba trở lên phải phẫu thuật thì được nghỉ thêm 03 ngày làm việc cho mỗi con tính từ con thứ ba trở đi.

**[175027:53]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 2. Chế độ thai sản > Điều 53. Thời gian nghỉ việc hưởng chế độ thai sản khi sinh con > Khoản 3–5
3. Ngày bắt đầu nghỉ việc hưởng chế độ thai sản quy định tại khoản 2 Điều này phải trong khoảng thời gian 60 ngày kể từ ngày vợ sinh con, trường hợp người lao động nghỉ nhiều lần thì ngày bắt đầu nghỉ việc của lần cuối cùng phải trong khoảng thời gian 60 ngày đầu kể từ ngày vợ sinh con và tổng thời gian nghỉ việc hưởng chế độ thai sản không quá thời gian quy định tại khoản 2 Điều này.
4. Trường hợp lao động nữ mang thai đôi trở lên mà khi sinh nếu có thai chết trong tử cung, thai chết trong khi chuyển dạ thì thời gian nghỉ việc hưởng chế độ thai sản và trợ cấp một lần khi sinh con được tính theo số thai bao gồm cả con sống, con chết và thai chết.
5. Trường hợp chỉ có mẹ hoặc cả cha và mẹ đều tham gia bảo hiểm xã hội bắt buộc mà mẹ chết sau khi sinh con thì cha hoặc người trực tiếp nuôi dưỡng được nghỉ việc hưởng chế độ thai sản để chăm sóc con đối với thời gian còn lại của người mẹ theo quy định tại khoản 1 Điều này. Trường hợp mẹ tham gia bảo hiểm xã hội bắt buộc nhưng không đủ điều kiện quy định tại khoản 2 hoặc khoản 3 hoặc khoản 5 Điều 50 của Luật này mà chết thì cha hoặc người trực tiếp nuôi dưỡng được nghỉ việc hưởng chế độ thai sản cho đến khi con đủ 06 tháng tuổi.

**[175027:53]** Luật Bảo hiểm xã hội 2024 > Chương V. Bảo hiểm xã hội bắt buộc > Mục 2. Chế độ thai sản > Điều 53. Thời gian nghỉ việc hưởng chế độ thai sản khi sinh con > Khoản 6–9
6. Trường hợp cha hoặc người trực tiếp nuôi dưỡng không nghỉ việc theo quy định tại khoản 5 Điều này thì ngoài tiền lương còn được hưởng trợ cấp thai sản đối với thời gian còn lại của người mẹ kể từ ngày liền kề sau ngày người mẹ chết theo quy định tại khoản 1 Điều này.
7. Trường hợp chỉ có cha tham gia bảo hiểm xã hội bắt buộc mà mẹ chết sau khi sinh con hoặc gặp rủi ro sau khi sinh mà không đủ sức khỏe để chăm sóc con theo xác nhận của cơ sở khám bệnh, chữa bệnh thì cha được nghỉ việc hưởng chế độ thai sản cho đến khi con đủ 06 tháng tuổi.
8. Đối với trường hợp lao động nữ sinh con, người lao động nhận nuôi con nuôi dưới 06 tháng tuổi, lao động nữ mang thai hộ khi sinh con, lao động nữ nhờ mang thai hộ thì thời gian nghỉ việc hưởng chế độ thai sản được tính là thời gian đóng bảo hiểm xã hội bắt buộc, người lao động và người sử dụng lao động không phải đóng bảo hiểm xã hội.
Đối với các trường hợp khác mà có thời gian nghỉ việc hưởng chế độ thai sản từ 14 ngày làm việc trở lên trong tháng thì thời gian này được tính là thời gian đóng bảo hiểm xã hội bắt buộc, người lao động và người sử dụng lao động không phải đóng bảo hiểm xã hội.
9. Thời gian nghỉ việc hưởng chế độ thai sản quy định tại các khoản 1, 4, 5, 6 và 7 Điều này tính cả ngày nghỉ lễ, tết, ngày nghỉ hằng tuần.

</details>
