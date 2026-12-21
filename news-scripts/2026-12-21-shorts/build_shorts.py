"""Build 10 vertical news shorts (1080x1920, ~25-30 s each) from news/2026-12-21-yahoo-japan-tin-nong.md.

Run from this folder:  python build_shorts.py
Needs: edge-tts (pip), ffmpeg and ffprobe on PATH, Windows Arial Bold font.
Background images are read from the main checkout's image-source/backgrounds/.
"""
import asyncio
import os
import subprocess
from pathlib import Path

import edge_tts

HERE = Path(__file__).resolve().parent
BG_DIR = Path(os.environ.get(
    "NEWS_BG_DIR",
    "C:/Users/h-loc/Desktop/codebyclaude/make_video/image-source/backgrounds"))
WORK = HERE / "work"
OUT = HERE / "output"
VOICE = "vi-VN-NamMinhNeural"
RATE = "+0%"   # the service rejects faster rates; speed is applied with ffmpeg atempo
TEMPO = 1.12
FONT = "C\\:/Windows/Fonts/arialbd.ttf"

# Each short: slug, and scenes of (narration, background, caption line 1, caption line 2).
SHORTS = [
    {"slug": "01-dong-dat-hokkaido", "scenes": [
        ("Tối ngày mười tám tháng mười hai, một trận động đất mạnh xảy ra ngoài khơi phía đông Hokkaido, Nhật Bản.",
         "sea-waves-unsplash.jpg", "ĐỘNG ĐẤT MẠNH", "NGOÀI KHƠI HOKKAIDO"),
        ("Hokkaido ghi độ rung mức năm mạnh. Số liệu độ lớn chưa thống nhất giữa các nguồn, khoảng bảy phẩy một đến bảy phẩy bốn.",
         "road-signage-unsplash.jpg", "ĐỘ RUNG MỨC 5", "SỐ LIỆU CHƯA KHỚP"),
        ("Cơ quan Khí tượng Nhật Bản cảnh báo khả năng động đất lớn tiếp theo, trong khoảng một tuần, cho 182 địa phương ven biển.",
         "port-containers-folk.png", "CẢNH BÁO 1 TUẦN", "182 ĐỊA PHƯƠNG VEN BIỂN"),
        ("Cơ quan này nói khả năng tăng hơn bình thường, nhưng không phải là dự đoán chắc chắn. Hãy theo dõi thông báo chính thức.",
         "sea-waves-unsplash.jpg", "KHÔNG PHẢI DỰ ĐOÁN CHẮC", "THEO DÕI THÔNG BÁO CHÍNH THỨC"),
    ]},
    {"slug": "02-nikkei-61000-yen", "scenes": [
        ("Theo Jiji Press trên Yahoo, chỉ số Nikkei tăng khoảng tám trăm yên trong phiên sáng.",
         "tokyo-street-unsplash.jpg", "NIKKEI TĂNG MẠNH", "KHOẢNG 800 YÊN"),
        ("Chỉ số tiến đến vùng sáu mươi mốt nghìn yên, mức cao nhất trong hai tuần qua.",
         "workers-dawn-folk.png", "VÙNG 61.000 YÊN", "CAO NHẤT TRONG 2 TUẦN"),
        ("Đây là tin về thị trường chứng khoán. Nhà đầu tư nên theo dõi các phiên giao dịch tiếp theo.",
         "factory-line-unsplash.jpg", "THỊ TRƯỜNG CHỨNG KHOÁN", "THEO DÕI CÁC PHIÊN TIẾP"),
    ]},
    {"slug": "03-si-quan-huan-luyen-rieng", "scenes": [
        ("Cảnh sát tỉnh Nagano đã bắt năm người, với cáo buộc gây thương tích sau cái chết của một sĩ quan Lục quân hai mươi lăm tuổi.",
         "diet-building-commons.jpg", "NĂM NGƯỜI BỊ BẮT", "SAU CÁI CHẾT CỦA MỘT SĨ QUAN"),
        ("Sự việc xảy ra sau một buổi huấn luyện riêng, không do quân đội tổ chức, ở thành phố Matsumoto.",
         "fuji-lake-unsplash.jpg", "HUẤN LUYỆN RIÊNG", "KHÔNG DO QUÂN ĐỘI TỔ CHỨC"),
        ("Bốn người trong số đó là quân nhân đang tại ngũ. Theo báo, nạn nhân từng bị đòi tiền để giữ kín việc tham gia.",
         "cabinet-meeting-folk.png", "4 NGƯỜI ĐANG TẠI NGŨ", "THEO BÁO: BỊ ĐÒI TIỀN"),
        ("Bộ trưởng Quốc phòng nói ông nhận thức rất rõ mức nghiêm trọng của vụ việc, khi có quân nhân đang tại ngũ bị bắt.",
         "diet-building-commons.jpg", "BỘ TRƯỞNG: NGHIÊM TRỌNG", "VỤ VIỆC ĐANG ĐƯỢC ĐIỀU TRA"),
    ]},
    {"slug": "04-tau-shinkansen-sanyo-dung", "scenes": [
        ("Sáng ngày hai mươi mốt tháng mười hai, tàu Shinkansen tuyến Sanyo bị đình chỉ giữa ga Hakata và ga Kokura, theo MBS.",
         "road-signage-unsplash.jpg", "TÀU SHINKANSEN DỪNG", "TUYẾN SANYO, KYUSHU"),
        ("Tàu bị dừng và chưa có thời điểm khôi phục. Ảnh hưởng đến đi lại buổi sáng ở vùng Kyushu.",
         "tokyo-street-unsplash.jpg", "CHƯA CÓ GIỜ KHÔI PHỤC", "ẢNH HƯỞNG ĐI LẠI BUỔI SÁNG"),
        ("Hành khách nên theo dõi thông tin từ đường sắt trước khi di chuyển.",
         "port-containers-folk.png", "THEO DÕI THÔNG TIN", "TRƯỚC KHI ĐI"),
    ]},
    {"slug": "05-asanoyama-sekiwake", "scenes": [
        ("Võ sĩ sumo Asanoyama được báo là sẽ trở lại hạng quan nhì, sekiwake, cho giải Hatsu tháng tới.",
         "river-bridge-unsplash.jpg", "ASANOYAMA", "TRỞ LẠI HẠNG QUAN NHÌ"),
        ("Theo tin trên Yahoo, đây là lần trở lại sau ba mươi hai giải.",
         "cabinet-meeting-folk.png", "SAU 32 GIẢI", "THEO TIN TRÊN YAHOO"),
        ("Thông tin này chưa được xác nhận. Hãy theo dõi bảng xếp hạng chính thức của Hiệp hội Sumo.",
         "river-bridge-unsplash.jpg", "CHƯA ĐƯỢC XÁC NHẬN", "THEO DÕI BẢNG XẾP HẠNG"),
    ]},
    {"slug": "06-khao-sat-thue-thuc-pham", "scenes": [
        ("Theo khảo sát của báo Yomiuri, khoảng một nửa số người không đánh giá cao việc giảm thuế tiêu dùng đối với thực phẩm.",
         "workers-dawn-folk.png", "NỬA SỐ NGƯỜI", "CHƯA ĐÁNH GIÁ CAO GIẢM THUẾ"),
        ("Trong cùng khảo sát, tỷ lệ ủng hộ nội các của Thủ tướng Takaichi được báo là 56%, mức thấp nhất.",
         "cabinet-meeting-folk.png", "NỘI CÁC TAKAICHI", "ỦNG HỘ 56 PHẦN TRĂM, THEO BÁO"),
        ("Đây là số liệu theo báo Yomiuri, chưa được đối chiếu với nguồn chính thức.",
         "diet-building-commons.jpg", "SỐ LIỆU THEO BÁO", "CHƯA ĐỐI CHIẾU NGUỒN CHÍNH THỨC"),
    ]},
    {"slug": "07-boj-tang-lai-suat-vay-mua-nha", "scenes": [
        ("Ngân hàng Trung ương Nhật Bản nâng lãi suất chính sách lên khoảng một phẩy năm phần trăm, có hiệu lực từ ngày hai mươi mốt tháng mười hai.",
         "bank-of-japan-commons.jpg", "BOJ TĂNG LÃI SUẤT", "LÊN KHOẢNG 1,5 PHẦN TRĂM"),
        ("Quyết định được thông qua với bảy phiếu thuận và hai phiếu chống.",
         "diet-building-commons.jpg", "7 THUẬN – 2 CHỐNG", "QUYẾT ĐỊNH NGÀY 18 THÁNG 12"),
        ("Với người vay theo lãi suất thả nổi, như vay mua nhà, khoản trả hằng tháng có thể tăng.",
         "tokyo-street-unsplash.jpg", "CÓ THỂ TĂNG", "NGƯỜI VAY LÃI SUẤT THẢ NỔI"),
        ("Hãy kiểm tra hợp đồng vay để biết lãi suất được điều chỉnh khi nào.",
         "road-signage-unsplash.jpg", "KIỂM TRA HỢP ĐỒNG", "ĐIỀU CHỈNH KHI NÀO?"),
    ]},
    {"slug": "08-rakuten-securities-ro-ri", "scenes": [
        ("Rakuten Securities thông báo có khả năng thông tin khách hàng bị rò rỉ do truy cập trái phép.",
         "tokyo-street-unsplash.jpg", "NGHI RÒ RỈ DỮ LIỆU", "RAKUTEN SECURITIES"),
        ("Công ty cho biết tối đa khoảng mười một phẩy hai lăm triệu tài khoản có thể bị ảnh hưởng.",
         "port-containers-folk.png", "11,25 TRIỆU", "TÀI KHOẢN CÓ THỂ BỊ ẢNH HƯỞNG"),
        ("Khoảng bốn phẩy bốn bảy triệu tài khoản có thông tin cá nhân như tên, địa chỉ và số điện thoại.",
         "bank-of-japan-commons.jpg", "4,47 TRIỆU", "THÔNG TIN CÁ NHÂN"),
        ("Công ty đã lập đội điều tra cùng với Mizuho và chuyên gia bên ngoài. Chưa xác nhận mật khẩu bị lộ.",
         "sea-waves-unsplash.jpg", "ĐANG ĐIỀU TRA", "MẬT KHẨU: CHƯA XÁC NHẬN"),
    ]},
    {"slug": "09-tuyet-roi-kanto", "scenes": [
        ("Tuyết rơi ở khu vực Kanto khiến năm người bị thương vì trượt ngã, theo Yahoo!ニュース.",
         "fuji-lake-unsplash.jpg", "TUYẾT RƠI KANTO", "5 NGƯỜI BỊ THƯƠNG"),
        ("Người đi đường nên đi chậm và chú ý mặt đường trơn khi có tuyết.",
         "river-bridge-unsplash.jpg", "ĐI CHẬM, CẨN THẬN", "MẶT ĐƯỜNG TRƠN"),
        ("Hãy theo dõi dự báo thời tiết mới nhất trước khi ra ngoài.",
         "road-signage-unsplash.jpg", "THEO DÕI DỰ BÁO", "TRƯỚC KHI RA NGOÀI"),
    ]},
    {"slug": "10-thu-hoi-tu-lanh-may-lam-da", "scenes": [
        ("Sáu hãng điện máy Nhật Bản thu hồi bộ phận máy làm đá trong tủ lạnh.",
         "factory-line-unsplash.jpg", "THU HỒI TỦ LẠNH", "SÁU HÃNG ĐIỆN MÁY"),
        ("Các hãng gồm Hitachi, Panasonic, Sharp, Sanyo, Aqua và Hisense.",
         "port-containers-folk.png", "HITACHI · PANASONIC", "SHARP · SANYO · AQUA · HISENSE"),
        ("Theo Bộ Y tế, Lao động và Phúc lợi, tổng số máy bị thu hồi vượt hai mươi hai triệu chiếc.",
         "hospital-kitchen-folk.png", "HƠN 22 TRIỆU MÁY", "THEO BỘ Y TẾ NHẬT BẢN"),
        ("Nếu gia đình bạn có máy thuộc diện thu hồi, hãy kiểm tra thông tin trên trang của hãng.",
         "workers-dawn-folk.png", "KIỂM TRA MÁY CỦA BẠN", "TRÊN TRANG CỦA HÃNG"),
    ]},
]


async def tts_to(text: str, mp3: Path) -> None:
    for attempt in range(1, 11):  # the Edge TTS service drops connections at random
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE).save(str(mp3))
            return
        except Exception as exc:
            if attempt == 10:
                raise
            print(f"  TTS retry {attempt} ({exc.__class__.__name__})")
            await asyncio.sleep(5 * attempt)


def probe(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def esc(text: str) -> str:
    # order matters: escape backslashes first, then filter-special characters
    for ch in ["\\", ":", "'", ",", "%"]:
        text = text.replace(ch, "\\" + ch)
    return text


def build_one(num: int, short: dict) -> Path:
    slug, scenes = short["slug"], short["scenes"]
    final = OUT / f"short-{slug}.mp4"
    if final.exists():  # already rendered in an earlier run
        print(f"[{num:02d}] {slug}: skipped, already exists")
        return final
    work = WORK / slug
    work.mkdir(parents=True, exist_ok=True)

    # 1. narration per scene, sped up with atempo
    durations = []
    for i, (text, _, _, _) in enumerate(scenes, 1):
        mp3 = work / f"scene{i}.mp3"
        asyncio.run(tts_to(text, mp3))
        fast = work / f"scene{i}_fast.mp3"
        subprocess.run(["ffmpeg", "-y", "-i", str(mp3), "-af", f"atempo={TEMPO}",
                        str(fast)], check=True, capture_output=True)
        fast.replace(mp3)
        durations.append(probe(mp3))

    # 2. one 1080x1920 clip per scene with captions
    clips = []
    for i, ((_, bg, cap1, cap2), dur) in enumerate(zip(scenes, durations), 1):
        d = dur + 0.25  # small tail so the line finishes
        clip = work / f"clip{i}.mp4"
        vf = (
            "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
            "eq=contrast=1.15:saturation=1.2,"
            "drawbox=x=0:y=1220:w=1080:h=330:color=black@0.55:t=fill,"
            f"drawtext=fontfile='{FONT}':text='{esc(cap1)}':fontsize=80:fontcolor=yellow:"
            "x=(w-text_w)/2:y=1270:borderw=4:bordercolor=black,"
            f"drawtext=fontfile='{FONT}':text='{esc(cap2)}':fontsize=54:fontcolor=white:"
            "x=(w-text_w)/2:y=1420:borderw=3:bordercolor=black,"
            f"fade=t=in:st=0:d=0.2,fade=t=out:st={d-0.2:.2f}:d=0.2"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(BG_DIR / bg), "-t", f"{d:.2f}",
            "-vf", vf, "-r", "30", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-preset", "veryfast", "-an", str(clip)], check=True, capture_output=True)
        clips.append(clip)

    # 3. narration track: scenes back to back, each padded to its clip length
    audio = work / "narration.wav"
    inputs, filt, labels = [], [], []
    for i, clip in enumerate(clips, 1):
        inputs += ["-i", str(work / f"scene{i}.mp3")]
        filt.append(f"[{i-1}:a]apad,atrim=0:{probe(clip):.2f},asetpts=N/SR/TB[a{i}]")
        labels.append(f"[a{i}]")
    filt.append("".join(labels) + f"concat=n={len(clips)}:v=0:a=1[aout]")
    subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filt),
                    "-map", "[aout]", "-ar", "44100", "-ac", "2", str(audio)],
                   check=True, capture_output=True)

    # 4. join clips with narration
    OUT.mkdir(exist_ok=True)
    concat_list = work / "clips.txt"
    concat_list.write_text("".join(f"file '{c.as_posix()}'\n" for c in clips), encoding="utf-8")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-i", str(audio), "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(final)],
        check=True, capture_output=True)
    print(f"[{num:02d}] {slug}: {sum(durations):.1f}s narration -> {final.name}")
    return final


def main():
    WORK.mkdir(exist_ok=True)
    for num, short in enumerate(SHORTS, 1):
        build_one(num, short)


if __name__ == "__main__":
    main()
