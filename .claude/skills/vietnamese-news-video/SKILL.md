---
name: vietnamese-news-video
description: Turn a Vietnamese daily-news script (scripts/<folder>/script.md) into a finished MP4 and a YouTube thumbnail in the approved news format - Vietnamese narration with dates spelled out, library background per scene, 8 fps captions, funny music from audio-source at -30 LUFS, subtitles kept as a separate file (not burned in), rendered directly with ffmpeg (no DaVinci Resolve). Use when asked to make a news video, bulletin, or thumbnail from a script in the same style as tin-nhat-hom-nay-ngay-08-12-2026.
---

# Vietnamese News Video

Usage: `/vietnamese-news-video <script-folder>` (e.g. `tin-nhat-hom-nay-ngay-08-12-2026`). The folder is under `scripts/` and holds `script.md`.

`reference/` holds the working scripts from the 08/12/2026 bulletin: `tts_scene.py`, `build_video.py`, `make_music.py`, `render_video.py`, `make_thumbnail.py`, and `README.md`. Copy them into the new folder; never edit the originals.

## Step 1: Check the script
- Read `scripts/<folder>/script.md`. Confirm every story has a source and a verification level. If the main story is unverified, or a supporting story has no content, stop and tell the user.
- Spell out every date that will be spoken ("ngày tám tháng mười hai"). Keep numeric dates only in source citations.

## Step 2: Create the project folder
- Create `scripts/<folder>/` and copy all five `.py` files from `reference/` into it.
- In `tts_scene.py`, replace `SCENES` with the new narration (one list of strings per scene). Keep `VOICE = "vi-VN-NamMinhNeural"` unless the user asks otherwise.
- In `build_video.py`, replace `BG` (a file name in `image-source/backgrounds/` per scene) and `CAPTION` (title and subtitle per scene). Check each file exists.
- In `make_thumbnail.py`, set `THUMB` (slug, background, tag, title lines, highlighted number, subline).
- Do not generate images with Figma AI unless the user approves: it uses credits.

## Step 3: Narration and clips
```
cd scripts/<folder>
python tts_scene.py          # narration for every scene
python build_video.py        # 8 fps clips, captions, subtitles.srt
```
Note the total length printed at the end; the music needs it.

## Step 4: Music
```
ffmpeg -y -ss 0 -t <TOTAL> -i "audio-source/1 Hour of Funny Music.m4a" \
  -af "afade=t=in:d=2,afade=t=out:st=<TOTAL-3>:d=3,loudnorm=I=-30:TP=-1.5:LRA=11" \
  -ar 44100 -ac 2 scripts/<folder>/assets/audio/music-funny-30lufs.wav
```
Tell the user that this music's licence must be checked before publishing.

## Step 5: Render the MP4 (no Resolve)
```
python render_video.py
```
Output: `output/tin-nhat-hom-nay-ngay-<slug>.mp4`, 24 fps, 1920×1080. Subtitles are not burned in.

## Step 6: Thumbnail
```
python make_thumbnail.py
```
Output: `output/thumbnail-<slug>.png`, 1280×720.

## Step 7 (optional): DaVinci Resolve
Only if the user asks for a Resolve timeline:
```
python .claude/skills/video-from-script/make_resolve_project.py scripts/<folder> --subtitles \
  --music scripts/<folder>/assets/audio/music-funny-30lufs.wav --music-db 0
cd scripts/<folder> && python -c "import build_video as b; b.write_srt(sorted(b.BG))"
```
The second command restores the sentence-split subtitles, because the helper overwrites them. Then the user runs **Workspace › Scripts › Build timeline - <folder>** in Resolve and exports from the Deliver page.

## Step 8: Report
Give the user the output paths and the total length. Say which claims were checked and which were only headlines. Say that the music licence must be checked before publishing.

## Notes
- After any narration edit: re-run `tts_scene.py <scene>`, then `build_video.py`, re-cut the music to the new total, and re-run `render_video.py` (and `make_thumbnail.py` if the title changed).
- Background images come from a shared library and may not match the story. Flag mismatches, such as a UN emblem in a court scene.
