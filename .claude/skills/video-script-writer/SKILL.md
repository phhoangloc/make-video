---
name: "video-script-writer"
description: "Pick from 10 video categories, then 10 compelling topics in that category, then write a full storytelling video script and save it to a folder in the project. Use when brainstorming and scripting videos."
---

# Video Script Writer

A 3-step flow: **Category → Topic → Script**, pausing at each step for the user to choose.

## Configuration

- **Output folder:** `scripts/<script-title>/` (relative to the root of the current project): each script gets its own folder inside `scripts/`.
- **Script language:** the language the user is writing in, unless they ask for another.
- **Script style:** **storytelling by default.** Every script is built as a story with a character, a goal, obstacles, and a lesson. Use a plain informative style only if the user asks for it.

If the user passes a category or topic when invoking the skill (e.g. `/video-script-writer history`), skip the matching step. If the user passes a language (e.g. `/video-script-writer tiếng Việt`), treat it as the script language and start at Step 1.

## Step 1 — Offer 10 categories

List **10 varied categories** with strong viewing potential, numbered 1–10. Give each a one-line description (why it's engaging, who the audience is).

Reference examples (not mandatory): Vietnamese history, Food & culture, Travel, Tech & AI, Programming / building products, Mysteries & surprising facts, Everyday psychology, Personal finance, Science made simple, Life abroad.

End with: *"Which category number do you pick? (or type a different one)"* and **stop and wait for the answer**.

## Step 2 — Offer 10 compelling topics

For the chosen category, offer **10 specific video topics**, numbered 1–10. Each includes:
- **Title** that sparks curiosity (written like a real video title, not generic)
- **Angle / hook** in one sentence: what makes viewers click

Topic criteria: an element of surprise, conflict, mystery, or clear benefit; specific enough for a single video; no overlap between topics; **able to carry a story** (a journey, a problem to solve, a discovery, a turning point).

If a topic depends on current events or recent figures, verify with web search before suggesting it.

End with: *"Which topic number do you pick? Roughly how long should the video be, and for which platform (YouTube, TikTok/Shorts…)?"* and **stop and wait for the answer**. If no length is given, default to a ~8–10 minute YouTube video.

## Step 3 — Write the script (storytelling)

If the content involves facts (history, statistics, events), research them first to make sure they are accurate. Never invent quotes or figures.

### Story rules

- **Character:** give the story one main character the viewer can follow. Use "you" (the viewer), "I" (the narrator), or a named character. If the character is fictional or a composite, say so in the Sources section. Do not infer a character's pronouns from their name; use "they" or the pronouns the user gives.
- **Goal and stakes:** early on, establish what the character wants and what it costs them if they fail.
- **Scenes, not lectures:** each Part is a scene with a concrete moment (a place, a person, an action, dialogue-style lines). Facts come through the story, not as a list.
- **Conflict and turn:** each scene ends with a complication or a question that pulls the viewer into the next one.
- **Lesson:** the story ends by showing what the character learned, and the viewer can apply it.
- **Real events:** if the story is based on real events, keep the facts accurate and stated as facts. Use fictional framing only where the source material supports it, and label it.

### Structure

Write the script in this structure (Markdown):

```markdown
# <Video title>

- **Category:** ...
- **Platform / length:** ...
- **Target audience:** ...
- **Story style:** Storytelling
- **Main character:** (who the viewer follows; fictional/composite or real)
- **Core message:** (one sentence)

## Alternative titles
1. ...
2. ...
3. ...

## Thumbnail idea
- Visual: ...
- Thumbnail text: ...

## Script

### 0:00 – Hook (≤ 15 seconds)
A cold open: drop the viewer into a tense or curious moment from the story.
**Narration:** ...
**Visuals / B-roll:** ...

### 0:15 – Intro
Introduce the character, what they want, and what is at stake.
**Narration:** ...
**Visuals / B-roll:** ...

### <timestamp> – Scene 1: <scene name>
Setup: where and what the character is doing.
**Narration:** ...
**Visuals / B-roll:** ...
**On-screen text:** (if any)
**Retention beat:** (end-of-scene question or cliffhanger, when it fits)

### <timestamp> – Scene 2: <scene name>
Complication: something goes wrong or a new question appears.
**Narration:** ...
**Visuals / B-roll:** ...
**On-screen text:** (if any)

... (further scenes, including the turning point)

### <timestamp> – Lesson
The character reflects; the viewer gets the practical takeaway, told through the story.
**Narration:** ...
**Visuals / B-roll:** ...

### <timestamp> – Outro
A question for the comments plus a short sign-off tied to the story (e.g. "See you on the river.").
**Narration:** ...
**Visuals / B-roll:** ...

## Sources
- (research used; any fictional or composite character noted here)
```

### Writing rules

- The opening hook must drop the viewer into a question or situation that makes them keep watching; no long greetings.
- Write narration for speaking: short sentences, easy to read aloud, with concrete sensory detail.
- Add a retention beat every 30–60 seconds (a question, a surprising detail, a cliffhanger, a scene change).
- Estimate timestamps at ~150 words per minute; the total must match the chosen length.
- Outro (user preference, default): a question for the comments plus a short sign-off tied to the story. No next-video teaser and no "subscribe" line unless the user asks for one.
- Short videos (TikTok/Shorts ≤ 60s): trim to Hook → one scene with a complication → short lesson and outro, and drop the thumbnail section.

## Step 4 — Save the file

1. Build `<script-title>` from the video title: lowercase, diacritics removed, spaces replaced with `-`, max ~60 characters.
2. Create `scripts/<script-title>/` at the project root (create `scripts/` too if it doesn't exist). If that folder already exists, add a suffix `-2`, `-3`, …
3. Save the script as `scripts/<script-title>/script.md`.
4. Tell the user the file path and give a 1–2 sentence summary (title, length, number of scenes). Don't paste the whole script into the chat.
5. Briefly ask whether they want any changes (tone, shorter version, an extra Shorts cut…).
