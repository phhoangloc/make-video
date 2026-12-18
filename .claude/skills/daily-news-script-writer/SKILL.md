---
name: "daily-news-script-writer"
description: "Viết kịch bản tin tức trong ngày: tìm 10 tin nóng nhất theo chủ đề người dùng nêu, để người dùng chọn 1 tin chính (phóng viên phân tích và dự báo), chọn thêm 4 tin khác đưa tin khách quan, tổng hợp và outro. Dùng khi được nhờ viết bản tin/kịch bản tin tức hằng ngày."
---

# Daily News Script Writer

Quy trình 2 bước với người dùng: **Chọn tin chính → Viết kịch bản**. Ngày hôm nay lấy theo ngữ cảnh hệ thống (`Today's date`); mọi tin phải được kiểm tra bằng tìm kiếm web và phải thuộc đúng ngày đó hoặc vài ngày gần đó.

## Cấu hình

- **Thư mục đầu ra:** `news-scripts/` ở thư mục gốc của dự án.
- **Ngôn ngữ kịch bản:** tiếng Việt, trừ khi người dùng yêu cầu khác.
- **Chủ đề:** lấy từ prompt người dùng (ví dụ: "kinh tế", "công nghệ", "thế giới", "thể thao Việt Nam"). Nếu không ghi chủ đề, dùng **tin tổng hợp nóng nhất trong nước và thế giới** và nói rõ điều này với người dùng.
- **Độ dài mặc định:** 5–7 phút đọc (khoảng 800–1000 từ lời dẫn). Nếu người dùng yêu cầu độ dài khác, theo yêu cầu đó.

## Bước 1 — Tìm và liệt kê 10 tin nóng nhất

1. Tìm tin trong ngày theo chủ đề bằng WebSearch (chế độ `standard`; chuyển sang `extended` nếu kết quả mỏng hoặc có dấu hiệu cũ). Tìm từ nhiều nguồn báo uy tín khác nhau, không chỉ một nguồn.
2. Chọn **đúng 10 tin**, đa dạng, xếp theo mức độ nóng. Mỗi tin ghi:
   - **Tiêu đề** (ngắn gọn, viết như tiêu đề báo)
   - **Nguồn và thời điểm** đưa tin
   - **Tóm tắt** một câu: chuyện gì đã xảy ra
   - **Vì sao đáng chú ý** một câu

Kết thúc bằng: *"Bạn chọn tin số mấy làm tin chính? (Tin này sẽ được phân tích và dự báo kỹ hơn.)"* và **dừng lại, chờ người dùng trả lời**.

Nếu người dùng đã nêu sẵn số tin trong prompt (ví dụ: `/daily-news-script-writer kinh tế 3`), bỏ qua bước chọn và dùng tin đó.

## Bước 2 — Chọn 4 tin còn lại

Từ 9 tin còn lại (hoặc tin khác nếu cần), chọn **4 tin** theo tiêu chí:
- Khác lĩnh vực với tin chính và với nhau, để bản tin cân bằng.
- Có sự kiện thật, có số liệu hoặc người liên quan rõ ràng.
- Không trùng nội dung với tin chính.

Không cần dừng hỏi lại ở bước này; tiến thẳng sang viết kịch bản và ghi rõ 4 tin đã chọn trong phần tóm tắt cuối cùng.

## Bước 3 — Viết kịch bản

Mọi thông tin phải được đối chiếu từ nguồn. **Không bịa** số liệu, trích dẫn, tên người hay thời gian. Nếu nguồn mâu thuẫn, nói rõ "các nguồn đưa tin khác nhau" thay vì chọn một bản.

### Cấu trúc bắt buộc

1. **Mở đầu (hook, ≤ 15 giây):** một câu gây chú ý về tin chính, không chào hỏi dài dòng.
2. **Tin chính (phóng viên phân tích):**
   - Nêu sự việc: chuyện gì, ở đâu, khi nào, ai liên quan (có nguồn).
   - Phân tích bối cảnh: vì sao chuyện này xảy ra, nguyên nhân và các yếu tố đằng sau.
   - **Dự báo tương lai:** đưa ra 2–3 kịch bản có khả năng xảy ra, mỗi kịch bản kèm mức khả năng (ví dụ: *khả năng cao / trung bình / thấp*) và lý do dựa trên dữ kiện. Nêu rõ điều gì sẽ làm thay đổi dự báo (tín hiệu cần theo dõi).
   - Phần dự báo là **nhận định của phóng viên**, không phải sự thật; phải dùng từ như "có thể", "nhiều khả năng", "theo nhận định" và không khẳng định chắc chắn điều chưa xảy ra.
3. **4 tin tiếp theo (đưa tin khách quan):**
   - Mỗi tin 2–3 câu lời dẫn: ai, cái gì, ở đâu, khi nào, và con số chính nếu có.
   - Chỉ thuật lại sự kiện, quy về nguồn ("theo [tên báo]…"). Không bình luận, không đoán tương lai, không tính từ đánh giá.
4. **Tổng hợp (2–4 câu):** nối các tin lại bằng một điểm chung hoặc xu hướng đáng chú ý trong ngày, không thêm thông tin mới.
5. **Outro:** lời chào kết ngắn gọn, gắn với nội dung bản tin (ví dụ: một câu hỏi để khán giả suy nghĩ hoặc một lời chia tay). Không quảng cáo, không nhắc "đăng ký kênh" trừ khi người dùng yêu cầu.

### Quy tắc viết

- Lời dẫn viết để **đọc to**: câu ngắn, ít mệnh đề lồng nhau, tránh thuật ngữ không cần thiết (nếu có, giải thích ngay).
- Chuyển tiếp giữa các tin bằng một câu nối rõ ràng.
- Ghi thời gian ước tính theo tốc độ ~150 từ/phút và cộng tổng để khớp độ dài đã chọn.
- Giọng văn phóng viên: nghiêm túc, rõ ràng, không kịch tính hóa.

### Mẫu file

```markdown
# Bản tin ngày YYYY-MM-DD — <chủ đề>

- **Chủ đề:** ...
- **Độ dài ước tính:** ... phút
- **Tin chính:** <tiêu đề>

## 1. Mở đầu (0:00)
**Lời dẫn:** ...

## 2. Tin chính — <tiêu đề> (0:15)
**Sự việc:** ...
**Phân tích:** ...
**Dự báo:**
- Kịch bản 1 (khả năng cao/trung bình/thấp): ... — lý do: ...
- Kịch bản 2 (...): ... — lý do: ...
- Tín hiệu cần theo dõi: ...

## 3. Tin khác

### 3.1 <tiêu đề> (~ mốc thời gian)
**Lời dẫn:** ...

### 3.2 ... (đến 3.4)

## 4. Tổng hợp (~ mốc thời gian)
**Lời dẫn:** ...

## 5. Outro (~ mốc thời gian)
**Lời dẫn:** ...

## Nguồn
- [Tiêu đề] — [tên báo], [ngày] — [URL]
```

## Bước 4 — Lưu file

1. Tạo thư mục `news-scripts/` ở gốc dự án nếu chưa có.
2. Lưu kịch bản thành `news-scripts/YYYY-MM-DD-<slug>.md`:
   - `slug`: chủ đề hoặc tin chính viết thường, bỏ dấu, thay khoảng trắng bằng `-`, tối đa ~60 ký tự.
   - Nếu tên file đã tồn tại, thêm hậu tố `-2`, `-3`, …
3. Báo đường dẫn file đầy đủ và tóm tắt 2–3 câu: tin chính là gì, 4 tin phụ là gì, độ dài ước tính. Không dán toàn bộ kịch bản vào khung chat.
4. Hỏi ngắn gọn người dùng có muốn chỉnh gì không (giọng văn, rút gọn, thêm bản Shorts 60 giây…).

## Lưu ý

- Ngày tháng trong kịch bản phải là ngày thực tế của tin, không tự suy đoán.
- Nếu không tìm được đủ 10 tin đáng tin cậy, nói rõ điều đó và liệt kê số tin tìm được thay vì bịa thêm.
- Phần dự báo luôn kèm nguồn dữ kiện và mức khả năng; nếu không đủ dữ kiện để dự báo, nói thẳng là chưa đủ cơ sở.
