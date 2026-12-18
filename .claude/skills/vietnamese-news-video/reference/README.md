# Quy trình làm video tin tức (format tin-nhat-hom-nay-ngay-08-12-2026)

Chạy các lệnh từ thư mục gốc `make_video/`, trừ khi có ghi khác. Có thể gọi skill `/vietnamese-news-video <tên-thư-mục>` để làm tự động các bước này.

## 1. Kịch bản
- Tạo thư mục `scripts/<slug>/` và viết `script.md` theo mẫu: tin chính có sự việc, phân tích, dự báo kèm mức khả năng; 4 tin phụ; tổng hợp; outro có câu hỏi.
- Kiểm chứng từng tin. Tin chưa xác nhận nội dung hoặc ngày phải ghi rõ trong kịch bản.
- Ngày viết bằng chữ trong lời đọc ("ngày tám tháng mười hai"). Ngày dạng số chỉ dùng trong nguồn tham khảo.

## 2. Mã nguồn của video
Sao chép từ `.claude/skills/vietnamese-news-video/reference/` vào `scripts/<slug>/`:
`tts_scene.py`, `build_video.py`, `make_music.py`, `render_video.py`, `make_thumbnail.py`.

Sửa:
- `tts_scene.py`: `SCENES` (lời đọc từng cảnh). Giọng mặc định `vi-VN-NamMinhNeural`.
- `build_video.py`: `BG` (ảnh nền trong `image-source/backgrounds/`) và `CAPTION` (chữ dưới màn hình).
- `make_thumbnail.py`: `THUMB` (nhãn, tiêu đề, con số nổi bật, dòng phụ, ảnh nền).

## 3. Giọng đọc và clip
```
python tts_scene.py          # giọng đọc cho mọi cảnh
python build_video.py        # clip 8 fps, chữ dưới màn hình, subtitles.srt
```
Ghi chú: `build_video.py` tạo `subtitles.srt` chia theo câu. Đây là file phụ đề rời, không ghi vào hình.

## 4. Nhạc nền
Cắt nhạc funny từ `audio-source/1 Hour of Funny Music.m4a`, dài bằng tổng thời lượng clip (in ra ở bước 3):
```
ffmpeg -y -ss 0 -t <TỔNG> -i "audio-source/1 Hour of Funny Music.m4a" \
  -af "afade=t=in:d=2,afade=t=out:st=<TỔNG-3>:d=3,loudnorm=I=-30:TP=-1.5:LRA=11" \
  -ar 44100 -ac 2 assets/audio/music-funny-30lufs.wav
```
Kiểm tra bản quyền của nhạc này trước khi đăng công khai.

## 5. Render video (không dùng DaVinci Resolve, không ghi phụ đề vào hình)
```
python render_video.py
```
Kết quả: `output/tin-nhat-hom-nay-ngay-<slug>.mp4` (24 fps, 1920×1080, AAC). Phụ đề không được ghi vào hình; file `assets/audio/subtitles.srt` dùng riêng nếu cần.

## 6. Thumbnail
```
python make_thumbnail.py
```
Kết quả: `output/thumbnail-<slug>.png` (1280×720). Sửa `THUMB` trước khi chạy.

## 7. Tùy chọn: DaVinci Resolve
Nếu muốn chỉnh timeline trong Resolve, dùng `make_resolve_project.py` của skill `video-from-script`:
```
python .claude/skills/video-from-script/make_resolve_project.py scripts/<slug> --subtitles \
  --music scripts/<slug>/assets/audio/music-funny-30lufs.wav --music-db 0
cd scripts/<slug> && python -c "import build_video as b; b.write_srt(sorted(b.BG))"
```
Sau đó mở Resolve, chạy **Workspace › Scripts › Build timeline - <slug>**, rồi xuất từ trang Deliver.

## Khi sửa lời đọc
- Chạy lại `tts_scene.py <số cảnh>`, rồi `build_video.py`.
- Cắt lại nhạc theo tổng thời lượng mới, rồi chạy lại `render_video.py`.

## Lưu ý
- Ảnh nền lấy từ thư viện chung có thể không đúng chủ đề (ví dụ cảnh tòa án có biểu tượng Liên Hợp Quốc). Nếu cần ảnh riêng, tạo bằng Figma AI, nhưng phải xác nhận trước vì tốn credit.
- Nếu một tin chưa xác minh được đủ, báo trước khi render.
