---
name: "create-podcast"
description: "Read a blog article from blog/<name>/article.md aloud in the same voice as the create-video house format and save it as an MP3 in podcast/<name>.mp3. Use when asked to turn a blog post into a podcast or audio episode."
---

# Create Podcast (MP3 from a blog article)

Reads a finished blog article aloud and saves one MP3 episode. The voice and pacing are the same as the videos made with `create-video`.

## Input

- **Blog:** the folder name `<name>` under `blog/` at the project root (for example `blog/petra-lost-city-mystery/`). The file read is `blog/<name>/article.md`. If the user gives no name, list the folders in `blog/` and ask which one to use. Do not guess.
- **Output:** `podcast/<name>.mp3` at the project root. If that file already exists, do not overwrite it silently: add a suffix `-2`, `-3`, … or ask the user.

## Voice (house format, same as create-video)

- Voice: `en-US-ChristopherNeural` (Edge TTS), rate `-15%`, pitch `-12Hz` (deep and slow).
- Pauses: 0.25 s after a comma, 1.0 s after `.`, `?` or `!`, 0.6 s after each paragraph or list item, 1.0 s after each heading.
- The voice is English. Only use it for English articles. For another language, ask the user first, because the house voice would not read it correctly.
- Keep these settings. Change them only if the user asks.

## What is read

- The article title, each heading, paragraphs, lists and FAQ answers, in order.
- Markdown is turned into speech: link text is read, URLs are dropped, bold and code marks are removed.
- Skipped: the `> **Meta description:**` line and everything from `## Sources` onward. The sources are not read aloud.
- Internal placeholder links such as `/blog/...` are read as their anchor text only.

## Steps

1. Check that `blog/<name>/article.md` exists. If not, stop and tell the user.
2. Make sure `podcast/` exists at the project root. The script creates it if needed.
3. Run the renderer from the project root:
   ```
   python .claude/skills/create-podcast/reference/build_podcast.py blog/<name>/article.md podcast/<name>.mp3
   ```
   It needs `ffmpeg` on PATH and the `edge-tts` Python package (already used by create-video).
4. Check the result: the file exists, and the printed phrase count is reasonable for the article length.
5. Report to the user in 2–3 sentences: the MP3 path, the approximate length of the episode (from `ffprobe` if available), and the voice used. Do not paste the article text into the chat.

## Rules

- Do not change the article while making the podcast.
- Do not add music, intro or outro unless the user asks. The house format for audio is voice only.
- Edge TTS is a network service. If a phrase fails after 3 tries, the script stops with an error. Report it and do not publish a partial file.
- Do not overwrite an existing `podcast/<name>.mp3` without asking.
