"""Vietnamese narration with Edge TTS for the 08/12/2026 Japan economy bulletin.

Pacing (house style): pause 0.25 s at every comma (also ; and :), 1.0 s at every
full stop (also ? and !). Each scene is cut at its punctuation and every piece is
voiced separately so those pauses are exact.
Scene audio is padded so that the voice starts at 0 s and the scene ends 2 s after
the last word (build_video.py adds SCENE_PAD of picture after the audio).

Writes assets/audio/scene-NN.mp3 + scene-NN.json (start/end of every phrase, used
for subtitles) and assets/audio/subtitles.srt is written by build_video.py.

Usage: python tts_scene.py [scene ...]   (default: all)
"""
import asyncio, json, re, subprocess, sys
from pathlib import Path
import edge_tts, imageio_ffmpeg

ROOT = Path(__file__).parent
AUD = ROOT / "assets" / "audio"
TMP = AUD / "_parts"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

VOICE = "vi-VN-NamMinhNeural"  # male narrator; HoaiMy is the female alternative
RATE, PITCH = "-10%", "-10Hz"
TAIL = 2.0
SCENE_PAD = 0.3
PAUSE_COMMA, PAUSE_STOP = 0.25, 1.0

SCENES = {
    1: ["Nền kinh tế Nhật Bản vừa bị điều chỉnh xấu hơn so với ước tính ban đầu. "
        "Nguyên nhân chính nằm ở xuất khẩu, và điều này có thể ảnh hưởng đến quyết định lãi suất tuần tới."],
    2: ["Văn phòng Nội các Nhật Bản công bố số liệu điều chỉnh GDP quý III năm 2026 hôm nay, ngày tám tháng mười hai. "
        "Tổng sản phẩm quốc nội thực tế giảm 0,8% theo tỷ lệ năm, so với mức giảm 0,1% trong ước tính sơ bộ. "
        "Tính theo quý, GDP giảm khoảng 0,2%."],
    3: ["Xuất khẩu ròng, tức xuất khẩu trừ nhập khẩu, kéo tăng trưởng xuống 0,7 điểm phần trăm, "
        "nặng hơn mức 0,6 điểm trong ước tính sơ bộ. "
        "Xuất khẩu hàng hóa và dịch vụ được điều chỉnh từ giảm 0,2% xuống giảm 0,9%."],
    4: ["Tiêu dùng cá nhân được điều chỉnh từ giảm 0,3% lên giảm 0,2%. "
        "Tiêu dùng chiếm hơn một nửa nền kinh tế, nên đây vẫn là yếu tố kéo tăng trưởng xuống. "
        "Đầu tư doanh nghiệp được điều chỉnh từ tăng 1,6% lên tăng 1,8%. "
        "Một báo cáo khác ghi đầu tư thiết bị tăng 5,4% so với cùng kỳ năm trước, chủ yếu từ thiết bị công nghệ thông tin phục vụ AI và trung tâm dữ liệu."],
    5: ["Các nhà kinh tế dự báo kinh tế gần như không tăng trưởng. "
        "Con số âm 0,8% thấp hơn kỳ vọng này. "
        "Có hai lực đối nghịch: xuất khẩu và tiêu dùng kéo tăng trưởng xuống, còn đầu tư vào AI là điểm sáng, nhưng chưa đủ để bù đắp."],
    6: ["Dự báo của phóng viên. "
        "Ngân hàng Trung ương Nhật Bản tăng lãi suất lên 1,5% tại cuộc họp tuần tới là khả năng cao. "
        "Điều chỉnh GDP khó làm thay đổi kế hoạch tăng 25 điểm cơ bản. "
        "Lãi suất tiếp tục tăng lên khoảng 1,75% hoặc 2,0% trước tháng 6 năm sau, rồi tạm dừng, là khả năng trung bình. "
        "Tín hiệu cần theo dõi là quyết định lãi suất, số liệu xuất khẩu tháng 12, chi tiêu hộ gia đình và đồng yên."],
    7: ["Chính phủ Nhật Bản không áp dụng lệnh cấm mạng xã hội đối với trẻ em trên toàn quốc. "
        "Hội đồng chuyên gia đã kết luận vào tháng 6 năm 2026 rằng lệnh cấm đồng loạt theo độ tuổi là không mong muốn. "
        "Thay vào đó, chính phủ hướng đến kiểm tra danh tính chặt chẽ hơn và trách nhiệm trực tiếp của nền tảng."],
    8: ["Mẫu minivan Nissan Elgrand được bình chọn là Xe của năm 2026 đến 2027. "
        "Thông báo được đưa ra ngày ba tháng mười hai. "
        "Elgrand đạt 1.135 điểm, bỏ xa Mazda CX-5 với 781 điểm và Toyota RAV4 với 655 điểm. "
        "Đây là lần thứ bảy Nissan đoạt giải."],
    9: ["Thủ tướng Takaichi cho biết Nhật Bản và Mỹ sẽ phối hợp chặt chẽ sau đợt đồng yên giảm gần đây. "
        "Từ đầu năm 2026, Bộ trưởng Tài chính Katayama và Bộ trưởng Kho bạc Mỹ Bessent đã thống nhất trao đổi thường xuyên về tỷ giá."],
    10: ["Chính phủ và các đảng cầm quyền đang điều chỉnh mức chi quốc phòng cho năm năm tới, từ năm tài chính 2027. "
         "Theo NHK, chính phủ đang cân nhắc tăng so với mức năm mươi nghìn tỷ yên ban đầu. "
         "Phía Bộ Quốc phòng cho rằng cần khoảng bảy mươi lăm đến tám mươi nghìn tỷ yên, còn phía Văn phòng Thủ tướng đang thảo luận trong khoảng năm mươi lăm đến sáu mươi nghìn tỷ yên. "
         "Chưa có quyết định cuối cùng."],
    11: ["Kinh tế quý III của Nhật Bản yếu hơn dự kiến vì xuất khẩu và tiêu dùng giảm, trong khi đầu tư AI là điểm sáng. "
         "Chính sách tiền tệ, quản lý mạng xã hội cho trẻ em, tỷ giá và ngân sách quốc phòng đều đang được điều chỉnh."],
    12: ["Bạn nghĩ Nhật Bản nên ưu tiên tăng trưởng hay kiểm soát lạm phát trong bối cảnh này? "
         "Chia sẻ ý kiến của bạn ở phần bình luận. "
         "Cảm ơn bạn đã theo dõi, hẹn gặp lại bạn vào ngày mai."],
}


def duration(path):
    err = subprocess.run([FFMPEG, "-i", str(path)], capture_output=True, text=True).stderr
    h, m, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(m) * 60 + float(s)


def pause_for(chunk):
    return PAUSE_STOP if chunk.rstrip()[-1:] in ".!?" else PAUSE_COMMA


async def voice(text, mp3):
    """Voice one chunk; return word timings [(word, start_s, end_s)]."""
    for attempt in range(3):
        try:
            words = []
            with open(mp3, "wb") as fh:
                async for ch in edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH,
                                                     boundary="WordBoundary").stream():
                    if ch["type"] == "audio":
                        fh.write(ch["data"])
                    elif ch["type"] == "WordBoundary":
                        words.append((ch["text"], ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
            return words
        except Exception:
            if attempt == 2:
                raise
            await asyncio.sleep(2)


def render_chunk(mp3, wav, pause):
    """Trim the TTS's own silences and add the exact pause."""
    af = ("silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
          f"apad=pad_dur={pause}")
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(mp3), "-af", af,
                    "-ar", "24000", "-ac", "1", str(wav)], check=True)


async def build(scene):
    TMP.mkdir(parents=True, exist_ok=True)
    AUD.mkdir(parents=True, exist_ok=True)
    parts, timings, t = [], [], 0.0
    for i, text in enumerate(SCENES[scene]):
        chunks = re.split(r"(?<=[,.;:!?])\s+", text.strip())
        p_start, p_end = None, None
        for k, chunk in enumerate(chunks):
            last = k == len(chunks) - 1
            pause = 0.0 if last else pause_for(chunk)
            mp3 = TMP / f"s{scene:02d}_{i:02d}_{k}.mp3"
            await voice(chunk, mp3)
            wav = mp3.with_suffix(".wav")
            render_chunk(mp3, wav, pause)
            d = duration(wav)
            if p_start is None:
                p_start = t
            p_end = t + d - pause
            parts.append(wav)
            t += d
        timings.append({"text": text, "start": round(p_start, 3), "end": round(p_end, 3)})
    lst = TMP / f"list{scene:02d}.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in parts), encoding="utf-8")
    out = AUD / f"scene-{scene:02d}.mp3"
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-af", f"apad=pad_dur={TAIL - SCENE_PAD},"
                           "acompressor=threshold=-18dB:ratio=3:attack=5:release=120,loudnorm=I=-16",
                    "-ar", "44100", "-b:a", "160k", str(out)], check=True)
    (AUD / f"scene-{scene:02d}.json").write_text(json.dumps(timings, indent=2, ensure_ascii=False), encoding="utf-8")
    print(out.name, f"{duration(out):.2f}s", flush=True)


if __name__ == "__main__":
    for s in [int(a) for a in sys.argv[1:]] or list(SCENES):
        asyncio.run(build(s))
