---
name: "create-video"
description: "Read a video script pasted in the prompt, then generate one image per scene in the requested visual style and save them to scripts/<name>/output/. Use when asked to create the images or visuals for a video from a script."
---

# Create Video (images from script)

Reads a script from the prompt, turns each scene into an image in the requested style, and saves everything to `scripts/<name>/output/`.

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
│   ├── 00-hook.png
│   ├── 01-scene-1-<short-slug>.png
│   └── ...
├── prompts.md        # style paragraph + the exact prompt used for each image
└── manifest.json     # scene timestamp, scene title, image file, prompt, status
```

Create `scripts/<name>/output/` (and `images/`) at the project root if they do not exist. If `output/` already has files, do not overwrite them silently: add a suffix `-2`, `-3`, … to the folder name, or ask the user.

## Steps

### 1 — Parse the script into scenes
- One image per `###` heading (Hook, Intro, each Scene, Lesson, Outro). Skip the Thumbnail section unless the user asks for it.
- For each scene, take the **Visuals / B-roll** line as the main description. Use the **Narration** line only for the mood and to check what the scene is about.
- Note any recurring character or place (for example the same family or the same temple) so it looks the same across scenes: write the same short description for it every time.

### 2 — Write the style paragraph
Write one style paragraph (from the Style input above). Use it word for word at the start of every prompt so all images match.

### 3 — Write one prompt per scene
Each prompt = style paragraph + scene description + character/place description + composition (framing, camera angle, aspect ratio).
- Do **not** put text, captions, or letters in the image. AI-generated text is often garbled. On-screen text is added in editing.
- Do not use real people's names or likenesses. Describe the look in general terms.
- Save every prompt in `prompts.md`.

### 4 — Generate the images
- Use the Figma MCP image tools (`generate_image`, or `generate_vector_illustration` for flat vector styles). They are deferred: load them with ToolSearch first, in one call, for example `select:` with the names you need. Read each tool's description for the exact parameters.
- Generate each image **once**. Run independent scenes in parallel.
- If a generation fails, retry once. If it still fails, mark that scene `failed` in `manifest.json`, keep going with the rest, and tell the user which scenes are missing.

### 5 — Save the files
- Download or export each image into `scripts/<name>/output/images/` with the file name pattern above.
- Write `manifest.json` with one entry per scene: `id`, `timestamp`, `title`, `file`, `prompt`, `status` (`done` / `failed`).

### 6 — Report
Tell the user, in 2–4 sentences: the output folder path, how many images were made, the style used, and any scene that failed. Do not paste the prompts or the images into the chat. Ask if they want any scene regenerated or the style changed.

## Render the video (house format)

After the images exist, render `output/video.mp4` with `reference/build_video.py` (copy it into `scripts/<name>/output/` and run it there; it reads `../script-en.md` and `images/`). It needs `ffmpeg`, `ffprobe` and Python with `edge-tts`.

**Script format the renderer reads** (`script-en.md`):
- One `### <timestamp> – <scene title>` heading per scene. The number of scenes must equal the number of images, in order.
- `**On-screen text:**` (optional): a title card, shown and read aloud first. Wrap the text in quotes or leave it bare.
- `**Narration:**` (required): read aloud, with captions at the bottom.
- `**Retention beat:**` (optional): a yellow card shown and read aloud at the end of the scene.

**House defaults** (set as constants at the top of the script):
- Voice: `en-US-ChristopherNeural`, rate `-15%`, pitch `-12Hz` (deep, slow).
- Pauses: 0.25 s after a comma, 1.0 s after `.`, `?` or `!`, 0.6 s at the end of each scene.
- Images: static, 1920×1080, 30 fps, no zoom.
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
- Generating images uses paid credits: generate each image once and avoid repeat runs.
