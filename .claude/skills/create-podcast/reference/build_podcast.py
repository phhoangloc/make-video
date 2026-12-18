#!/usr/bin/env python3
"""Read a blog article aloud and save it as an MP3 podcast episode.

Usage:
    python build_podcast.py <blog/<name>/article.md> <podcast/<name>.mp3>

Voice and pauses match the create-video house format (build_video.py):
Edge TTS en-US-ChristopherNeural, rate -15%, pitch -12Hz, 0.25 s after a comma,
1.0 s after a full stop, ? or !, and a pause after each block.
Needs ffmpeg on PATH and the edge-tts package.
"""
import asyncio
import os
import re
import shutil
import sys
import tempfile

import edge_tts

# House voice (same as create-video / build_video.py)
VOICE = "en-US-ChristopherNeural"
RATE = "-15%"
PITCH = "-12Hz"
COMMA_PAUSE = 0.25
STOP_PAUSE = 1.0
HEADING_PAUSE = 1.0   # silence after a heading
BLOCK_PAUSE = 0.6     # silence after a paragraph or list item
SR = 24000
FFMPEG = "ffmpeg"

# Sections that are read aloud as a list of links, not as a story
SKIP_FROM_HEADINGS = {"sources"}


def clean(text):
    """Turn one line of Markdown into plain speech."""
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)       # images
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)  # [anchor](url) -> anchor
    text = re.sub(r"https?://\S+", "", text)              # bare URLs
    text = re.sub(r"[*_`]", "", text)                     # bold, italics, code marks
    text = re.sub(r"\s+", " ", text).strip()
    return text


def read_blog(md):
    """Return (title, blocks). Each block is (kind, text), kind = 'heading' or 'para'."""
    title = ""
    blocks = []
    for raw in md.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith(">"):          # meta description and other notes
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m:
            text = clean(m.group(2))
            if m.group(1) == "#" and not title:
                title = text
                blocks.append(("heading", text))
                continue
            if text.lower() in SKIP_FROM_HEADINGS:
                break                      # stop at the Sources list
            blocks.append(("heading", text))
            continue
        line = re.sub(r"^([-*]|\d+\.)\s+", "", line)   # list markers
        text = clean(line)
        if text:
            blocks.append(("para", text))
    return title, blocks


def split_phrases(text):
    """Split into (phrase, pause_seconds): commas get a short pause, sentence ends a long one."""
    parts = []
    for m in re.finditer(r"[^,.?!]+[,.?!]?", text):
        chunk = m.group(0).strip()
        if not chunk:
            continue
        end = chunk[-1]
        if end == ",":
            parts.append((chunk[:-1].strip(), COMMA_PAUSE))
        elif end in ".?!":
            parts.append((chunk[:-1].strip(), STOP_PAUSE))
        else:
            parts.append((chunk, 0.0))
    # Drop chunks with no letters or digits (e.g. a lone quote mark): Edge TTS returns no audio for them
    return [(p, s) for p, s in parts if any(c.isalnum() for c in p)]


def build_segments(blocks):
    """List of (speech_text_or_None, pause_seconds_after)."""
    segments = []
    for kind, text in blocks:
        if kind == "heading" and text[-1] not in ".?!":
            text += "."                    # make the heading end with a falling tone
        for phrase, pause in split_phrases(text):
            segments.append((phrase, pause))
        if kind == "heading":
            segments.append((None, HEADING_PAUSE))
        else:
            segments.append((None, BLOCK_PAUSE))
    return segments


def run(cmd):
    import subprocess
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise SystemExit(f"ffmpeg failed ({r.returncode}):\n{r.stderr.decode('utf-8', 'replace')[-1500:]}")


def silence(seconds, path):
    run([FFMPEG, "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=mono",
         "-t", f"{seconds:.3f}", "-c:a", "pcm_s16le", path])


async def synth(text, path):
    for attempt in range(3):
        try:
            await edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH).save(path)
            return
        except Exception:
            if attempt == 2:
                raise
            await asyncio.sleep(2)


async def render(segments, work, out, title):
    wavs = []
    silences = {}
    for i, (text, pause) in enumerate(segments):
        if text:
            mp3 = os.path.join(work, f"p{i:04d}.mp3")
            await synth(text, mp3)
            wav = mp3[:-4] + ".wav"
            run([FFMPEG, "-y", "-loglevel", "error", "-i", mp3, "-ar", str(SR), "-ac", "1",
                 "-c:a", "pcm_s16le", wav])
            wavs.append(wav)
        if pause > 0:
            key = f"{pause:.2f}"
            if key not in silences:
                silences[key] = os.path.join(work, f"sil_{key}.wav")
                silence(pause, silences[key])
            wavs.append(silences[key])

    listfile = os.path.join(work, "list.txt")
    with open(listfile, "w", encoding="utf-8") as f:
        for p in wavs:
            f.write(f"file '{os.path.abspath(p).replace(chr(92), '/')}'\n")
    run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", listfile,
         "-c:a", "libmp3lame", "-b:a", "192k", "-ac", "1",
         "-metadata", f"title={title}", "-metadata", "artist=Podcast",
         out])


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: build_podcast.py <blog/<name>/article.md> <podcast/<name>.mp3>")
    src, out = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        title, blocks = read_blog(f.read())
    if not blocks:
        raise SystemExit("No readable text found in the article.")
    segments = build_segments(blocks)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    work = tempfile.mkdtemp(prefix="podcast_")
    try:
        asyncio.run(render(segments, work, out, title or "Podcast"))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print(f"Saved {out} ({sum(1 for t, _ in segments if t)} phrases)")


if __name__ == "__main__":
    main()
