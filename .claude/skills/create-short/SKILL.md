---
name: "create-short"
description: "Read a news file named in the prompt (for example news/2026-12-21-yahoo-japan-tin-nong.md), find each news item in it, and turn every item into a vertical 9:16 short-video MP4 with Vietnamese narration, captions, a title and background music, saved to short-video/<date>/. Use when asked to make shorts or short videos from a news list or from a news file."
---

# Create Short (news file → vertical shorts)

Reads one news file, treats each news item in it as one short, and renders each short as a 1080×1920 MP4.

## Input

- **News file (required):** the path given in the prompt, e.g. `news/2026-12-21-yahoo-japan-tin-nong.md`. If no path is given, ask for it. Do not invent news.
- **Which items:** all items by default. If the prompt names some (for example "tin 1, 3 và 8"), make only those.
- **Date:** taken from the file name (`YYYY-MM-DD`). Used for the output folder.

Run every command from the project root (`make_video/`), where `news/`, `image-source/`, `bmg/` and `short-video/` live.

## Output

```
short-video/<date>/
├── short-01-<slug>.mp4      # 1080×1920, 30 fps, AAC audio
├── short-02-<slug>.mp4
├── plan.json                # the plan this run used (narration, background, title per item)
└── _work/                   # intermediate files (delete after a successful run)
```

Names follow the existing `short-video/2026-12-21/` set: `short-NN-<slug>.mp4`, with the slug in lowercase ASCII (diacritics removed, spaces as `-`, at most ~50 characters). If `short-video/<date>/` already has MP4 files, do not overwrite them: use `<date>-2`, `<date>-3`, … as the folder name, or ask the user.

## Steps

### 1 — Read the file and list the items
- Read the file. Each `## <number>. <title>` section is one news item. Ignore the top heading and the intro line.
- For each item read the `**Tóm tắt:**` (summary) and `**Vì sao đáng chú ý:**` (why it matters) lines. Read `**Lưu ý:**` (note) too, because it says what was not verified.
- Show the user the item list (number and title) and the items you will make, in 2–4 lines. If the prompt asked for all items, go ahead without waiting.

### 2 — Check facts before narrating
- Use only facts in `Tóm tắt`. If a `Lưu ý` says a figure or claim is **unverified**, do not state it as fact: drop it, or attribute it ("theo nguồn tin Yahoo", "chưa được xác nhận").
- If the file gives two different figures for one event (for example magnitude 7.1 in the title and 7.4 in the body), say the one the note supports, or the one that matches the title, and mention the conflict in your final report.
- Never write a news item that is not in the file.

### 3 — Write the narration (Vietnamese)
Narration is what the voice reads. Rules:
- Length: 2–4 short sentences, about 15–35 seconds of speech. Shorts must stay under 60 seconds.
- Open with the news in one sentence (what happened, where). Then one or two facts. End with why it matters, in the words of `Vì sao đáng chú ý`, or with the next thing to watch.
- Spell out dates and numbers the way they are read aloud: "ngày mười tám tháng mười hai", "bảy phẩy bốn" (7,4), "sáu mươi mốt nghìn yên" (61.000 yên). Write dates in the narration in words, never as `18/12`.
- Use sentence punctuation (`.`, `?`, `!`, `,`). The voice pauses at those points, and captions are split by sentence.
- Keep proper names as in the source, with Vietnamese transliteration where it exists (Hokkaido, Nikkei, Nội các Takaichi).

### 4 — Pick a background for each item
- List `image-source/backgrounds/` and choose one image per item that fits the topic (for example `bank-of-japan-commons.jpg` for interest rates, `port-containers-folk.png` for trade, `sea-waves-unsplash.jpg` for a sea earthquake, `tokyo-street-unsplash.jpg` for a city story). Reuse is fine.
- If no image fits an item, say so in the report. Do not generate images with Figma AI unless the user approves: it uses paid credits.
- Use absolute paths in the plan.

### 5 — Write the plan
Write `short-video/<date>/plan.json`:

```json
{
  "out_dir": "<absolute path to short-video/<date>>",
  "voice": "vi-VN-NamMinhNeural",
  "rate": "-5%",
  "pitch": "-5Hz",
  "font": "Arial",
  "music": "<absolute path to bmg/news.mp3, or empty string>",
  "items": [
    {"file": "short-01-dong-dat-hokkaido.mp4",
     "title": "Động đất M7,4 ngoài khơi đông Hokkaido",
     "narration": "…Vietnamese narration from step 3…",
     "background": "<absolute path to the image from step 4>"}
  ]
}
```

- `title` is shown at the top of the frame for the whole short. Keep it under ~60 characters, and use the item title from the file (shortened if needed).
- `music`: use `bmg/news.mp3` if it exists, otherwise an empty string. The music is mixed at low volume under the voice.
- Voice `vi-VN-NamMinhNeural` is the house default. Change it only if the user asks.

### 6 — Render
```
python .claude/skills/create-short/reference/make_shorts.py short-video/<date>/plan.json
```
- The script prints one `Done:` line per short with its length. It needs `edge-tts` and `imageio-ffmpeg`. If one is missing, run `pip install edge-tts imageio-ffmpeg` and try again.
- Edge TTS sometimes drops the connection with `ConnectionClosedBeforeAudio`. The script retries up to 5 times. If it still fails, run it again later; the finished shorts are kept.
- Each short is rendered in order. If one fails, fix its narration or background and re-run the whole plan with the finished shorts removed from `items` (so they are not made twice).

### 7 — Check and clean up
- Confirm each MP4 exists and is about 1080×1920. Optional: extract one frame per short to check the title and captions fit.
- Delete `short-video/<date>/_work/` after a successful run.

### 8 — Report
Give the user, in short form:
- the output folder, the list of MP4 files and their lengths;
- the items that were skipped or changed, and why (for example an unverified figure left out, or a conflicting figure);
- items where the background does not match the story;
- anything that failed.

Do not paste the narration or the plan into the chat unless the user asks.

## Notes
- The captions are timed by sentence length, so they are close to the voice but not exact word-by-word. Good enough for Shorts; say so if the user wants word-level timing.
- Music licence: check it before publishing publicly, as in `vietnamese-news-video`.
- Do not change the news file. Do not change `reference/make_shorts.py` for one run; put run-specific settings in `plan.json`.
- Existing shorts in `short-video/2026-12-21/` were made with a different pipeline (ukiyo-style backgrounds, `backgrounds-ukiyo/`). This skill does not regenerate them.
