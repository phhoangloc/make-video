---
name: "create-video"
description: "Read a video script pasted in the prompt, split each narration into several shots, generate one image per shot with Google Flow in Chrome, and render an animated video in scripts/<name>/output/. Use when asked to create a video, or the images for a video, from a script."
---

# Create Video (script → shots → Flow images → animated video)

1. Read the script from the prompt.
2. Split each narration into several shots.
3. Generate one image per shot with Google Flow, using Chrome.
4. Render the video with zoom and pan animation.

## Input

- **Script:** the full script text pasted in the prompt (Markdown in the format of `video-script-writer`, with `### <timestamp> – <scene>` headings and `**Visuals / B-roll:**` lines). If the script is missing, ask for it. Do not invent one.
- **Name:** the folder name `<name>`. If not given, use the script's title, lowercased, diacritics removed, spaces replaced with `-`, max ~60 characters.
- **Style:** the visual style the user asks for. If none is given, use the **house style**:
  > Contemporary Vietnamese folk art (modern Đông Hồ / Hàng Trống woodblock look): flat colour fields, bold outlines, stylised figures, decorative borders, warm palette, no photorealism.

  Use any other style the user names (for example: watercolour, anime, pixel art, comic, or a specific artist's look) in place of the house style. Apply the style to every image.
- **Aspect ratio:** 16:9 for YouTube by default (1536×864 from the model). Use 9:16 if the script is for Shorts or TikTok.

## Output

```
scripts/<name>/output/
├── images/
│   ├── 000-hook-a.png
│   ├── 001-hook-b.png
│   └── ...
├── prompts.md        # style paragraph + the exact prompt used for each image
├── manifest.json     # one entry per shot (see step 6)
└── video.mp4
../script.md          # the pasted script, saved unchanged
../script-en.md       # the copy the renderer reads (format below)
```

Create `scripts/<name>/output/` (and `images/`) at the project root if they do not exist. If `output/` already has files, do not overwrite them silently: add a suffix `-2`, `-3`, … to the folder name, or ask the user.

## Steps

### 1 — Read the script
- Take the script from the prompt. Save it unchanged to `scripts/<name>/script.md`.
- Write `scripts/<name>/script-en.md` in the renderer format below. Copy the narration word for word. If the narration is not in English, stop and ask: the house voice is English only.
- One scene per `###` heading (Hook, Intro, each Scene, Lesson, Outro). Skip the Thumbnail section unless the user asks for it.

### 2 — Split each narration into shots
- Cut each narration into short pieces, one visual idea each: usually one sentence, or one clause of a long sentence.
- Aim for 2–5 seconds per shot. This voice reads about 2 words per second plus pauses, so about 4–10 words. In the hook, aim for 1–3 seconds.
- The pieces of a scene, joined in order, must equal its narration exactly. The renderer uses their length to time the cuts.
- Decide what each shot shows, using the piece of narration and the scene's **Visuals / B-roll** line. Vary the framing (wide, close-up, detail, top view) between neighbouring shots.
- Do not let an image give away an answer before the narration does.
- Note any recurring character or place so it is described with the same words every time.
- Tell the user the number of shots before generating, because each image may use Flow credits.

### 3 — Write the prompts
- Write one style paragraph (from the Style input) and use it word for word at the start of every prompt.
- Prompt = style paragraph + shot description + character/place description + composition (framing, angle, aspect ratio). Leave the bottom of the frame calm for captions, and keep the subject away from the edges so a zoom does not cut it off.
- No text, captions or letters in the image. On-screen text is added in editing.
- No real people's names or likenesses.
- Save every prompt in `prompts.md`.

### 4 — Generate the images in Google Flow with Chrome
- Load the Chrome tools with one ToolSearch call (`tabs_context_mcp`, `tabs_create_mcp`, `navigate`, `computer`, `find`, `read_page`, `browser_batch`, `tabs_close_mcp`), then open `https://labs.google/fx/tools/flow` in a new tab.
- The user must already be signed in. If a sign-in page, CAPTCHA, terms box, or out-of-credits or upgrade message appears, stop and ask the user. Never type a password, accept terms, or buy credits.
- Start a new project. Choose image generation (not video), the aspect ratio, and 1 output per prompt. Note the model and the credit cost shown.
- The Flow interface changes often: take a screenshot and use `find` to locate controls. Do not rely on fixed coordinates.
- Generate one shot at a time: enter the prompt, submit, wait for the result, and check it (right subject, matching style, no text). Retry once if it fails or is clearly wrong, then mark the shot `failed` and go on.
- If Flow offers a reference image (ingredient) option, use the first good image of a recurring character for later shots.
- If the same browser action fails 2–3 times, stop and tell the user what happened.

Seen in Flow on 2026-12-23 (check, it may have changed):
- The site is now `flow.google.com`. New project: scroll down to the "New project" tile ("Dự án mới").
- A project has a chat panel on the right. Set the model, 16:9 and x1 outputs under the panel's settings icon → default image mode.
- Prefix each prompt with "Generate exactly one image with this prompt:". Wait about 40 s per image.
- If the prompt is still in the box after pressing Return, click the arrow button.
- Each image card has its own download button. It saves a `.jpg` with a descriptive name straight to Downloads.

### 5 — Save the images
- Downloading needs the user's permission. Ask once for the whole batch, giving the number of files and the source (Google Flow), before the first download.
- Download each image right after it is checked, then move it from the browser's Downloads folder to `output/images/` under its shot name (`000-hook-a.png`). Keep the file's real extension. Only move files that this run downloaded.

### 6 — Write the manifest
`manifest.json` is a list in playing order, one entry per shot:

```json
{"id": 0, "scene": 0, "file": "images/000-hook-a.png", "text": "You are floating high above Africa.",
 "effect": "zoom_in", "prompt": "...", "status": "done"}
```

- `scene` is the 0-based scene number in `script-en.md`.
- `text` is the shot's piece of narration from step 2.
- `effect` is one of `zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `pan_up`, `pan_down`.
- For a failed shot, remove nothing: point `file` at the neighbouring shot's image and set `status` to `failed`.

Choose the effect to suit the shot: `zoom_in` for a reveal or a detail, `zoom_out` for scale or an ending, pans for landscapes and movement. Do not give two neighbouring shots the same effect.

### 7 — Render and report
Render `output/video.mp4` (see below). Check a few frames. Then report in 2–4 sentences: the output path, the number of shots, the style, and any failed shot. Ask if any shot should be redone.

## Render the video (house format)

Copy `reference/build_video.py` to `scripts/<name>/output/` and `reference/NotoSans.ttf` to `output/fonts/`, then run the script there. It reads `../script-en.md`, `manifest.json` and `images/`. It needs `ffmpeg`, `ffprobe` and Python with `edge-tts`.

**Script format the renderer reads** (`script-en.md`):
- One `### <timestamp> – <scene title>` heading per scene. Each scene has one or more shots in `manifest.json`.
- `**On-screen text:**` (optional): a title card, shown and read aloud first. Wrap the text in quotes or leave it bare.
- `**Narration:**` (required): read aloud, with captions at the bottom.
- `**Retention beat:**` (optional): a yellow card shown and read aloud at the end of the scene.

**House defaults** (set as constants at the top of the script):
- Voice: `en-US-ChristopherNeural`, rate `-15%`, pitch `-12Hz` (deep, slow).
- Pauses: 0.25 s after a comma, 1.0 s after `.`, `?` or `!`, 0.6 s at the end of each scene.
- Images: animated with a slow zoom or pan (12%), cut on the narration, 1920×1080, 30 fps. Title cards play over the scene's first shot, retention cards over its last.
- Music: `bmg/` at the project root, looped, volume 0.15, fade in 2 s and fade out 4 s.
- Captions: Noto Sans (`reference/NotoSans.ttf`, copy to `output/fonts/`), size 16, white text on a 50% black box, no outline.
- On-screen title card (`**On-screen text:**`): Noto Sans 84, centred, bold flag on, **yellow** text with a light grey (`#C8C8C8`) 2 px outline, no background box.
- Retention card (`**Retention beat:**`): Noto Sans 84, centred, bold flag on, **white** text with **no outline**, no background box.
- Both cards: the frame is dimmed 60% behind the card. The text rises 60 px and fades in over 0.6 s, and fades out over 0.4 s.
- Shorts (`reference/build_short.py`): same card styles, using a 1080×1920 frame (font 78). The hook scene is read straight from `script-en.md`, and the blurred-background vertical layout is used.
- Card blocks get no caption, so the same line does not appear twice.

**Known limit:** only the variable `NotoSans.ttf` is available, so the bold flag gives a synthetic bold. To get true bold, add a static `NotoSans-Bold.ttf` to `output/fonts/`.

## Rules
- Keep the style identical across all images in one run.
- Do not overwrite earlier output without asking.
- Do not change the script itself.
- Generating images may use paid credits: generate each shot once and retry at most once.
