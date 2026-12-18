---
name: "create-blog"
description: "Pick from 10 blog categories, then 10 SEO-friendly topics in that category, then write a full blog post package (article + SEO brief) in simple, friendly English and save it to blog/<name>/. Use when brainstorming and writing SEO blog posts."
---

# Create Blog

A 4-step flow: **Category → Topic → Article + SEO → Save**, pausing at each choice for the user.

## Configuration

- **Output folder:** `blog/<name>/` (relative to the root of the current project). Each blog gets its own folder inside `blog/`.
- **Writing language:** English by default, unless the user asks for another language. Write the whole article and SEO brief in that language.
- **Writing style:** simple, warm, close to the reader. Address the reader as "you". Short sentences, everyday words, no jargon unless it is explained. Avoid stiff, formal phrasing.
- **Reader level:** write for people who are learning English. Use common words and short sentences (about 15 words or fewer). Avoid idioms, phrasal verbs where a plain word works, and complex grammar. When a harder word is needed, explain it right away in simple words or in parentheses. Keep the SEO keyword and the facts unchanged.
- **Output:** save only the finished easy-English text as `article.md`. Do not create a second article file unless the user asks for one.
- **Default length:** 1,200–1,800 words for the article (a long guide can go to ~2,500 if the user asks for depth).

If the user passes a category or topic when invoking the skill (e.g. `/create-blog personal finance`), skip the matching step. If the user passes a language or length, apply it and start at Step 1.

## Step 1 — Offer 10 categories

List **10 varied categories** with strong search and reader potential, numbered 1–10. Give each a one-line description: why people search for it and who the reader is.

Reference examples (not mandatory): Personal finance, Healthy habits, Home cooking, Learning English, Beginner programming, Remote work, Productivity and life skills, Travel planning, Simple AI and tech, Home and garden.

End with: *"Which category do you choose? (number, or type another category)"* and **stop and wait for the answer**.

## Step 2 — Offer 10 SEO topics

For the chosen category, offer **10 specific blog topics**, numbered 1–10. Each includes:
- **Title** written like a real article title, with the main keyword near the front
- **Main keyword** and its estimated search intent: informational, how-to, comparison, or local
- **Angle** in one sentence: why a reader would click and stay

Topic criteria: people actually search for it (a question, a problem, a "how to", a "best of", a comparison); specific enough for one article; no overlap between topics; a clear answer the reader can use; room for a useful list, steps or a checklist.

If a topic depends on current events, prices, laws or recent figures, verify with web search before suggesting it.

End with: *"Which topic do you choose? Do you want a length other than 1,200–1,800 words?"* and **stop and wait for the answer**. If no length is given, use the default.

## Step 3 — Write the article and SEO brief

Research facts first if the topic involves numbers, laws, prices, places, history or events. Never invent statistics, quotes or sources.

### Article rules

- **One main keyword.** Put it in the SEO title, the first 100 words, the H1 (or the heading closest to it), at least one H2, the slug and the meta description. Use related terms naturally elsewhere. Never repeat the keyword unnaturally.
- **Answer first.** The intro (2–4 short sentences) names the problem and promises the answer. No long greetings.
- **Scannable structure.** Use H2 and H3 headings that read like questions or clear steps. Add bullet lists, numbered steps or a small table where they help. Keep paragraphs to 2–4 lines.
- **Simple language.** Explain any term the first time it appears. Use everyday examples when they help. Write so an English learner can follow every sentence: common words, short sentences, and no idioms.
- **Useful, not padded.** Every section should answer something the reader would ask. Cut filler.
- **Reader trust.** Name real sources for facts, and say when advice is general rather than universal.
- **Internal links.** Suggest 2–4 links to other articles on the same site (as `[anchor text](/blog/<slug>)` placeholders). Use descriptive anchor text, never "click here".
- **External links.** Link to 1–3 authoritative sources where they support a claim.
- **Images.** Suggest a featured image and 2–3 in-article images, each with alt text that describes the image and includes the keyword when natural.
- **FAQ.** End with 3–5 questions a reader would ask, each answered in 2–3 sentences. These suit featured snippets.
- **Close.** A short summary and one clear next step for the reader. No hard sell unless the user asks for one.

### Article file structure

Write `article.md` in this structure:

```markdown
# <H1 title>

> **Meta description:** <140–160 characters>

<intro: 2–4 sentences, main keyword in the first 100 words>

## <H2 heading 1>
<body>

### <H3 if needed>
<body>

## <H2 heading 2>
...

## Frequently Asked Questions
### <Question 1>?
<answer in 2–3 sentences>
...

## Conclusion
<summary + one next step for the reader>

## Sources
- <source 1>
- <source 2>
```

### SEO brief structure

Write `seo.md` in this structure:

```markdown
# SEO brief: <title>

## Keywords
- **Main keyword:** ...
- **Search intent:** informational / how-to / comparison / local
- **Secondary keywords (3–5):** ...
- **Related keywords (questions people type):** ...

## SEO tags
- **SEO title (≤ 60 characters):** ...
- **Meta description (140–160 characters):** ...
- **Slug (lowercase, hyphen-separated):** `<slug>`
- **Featured image:** description + alt text
- **In-article images:** description + alt text (2–3 images)

## Structure & length
- **Estimated word count:** ...
- **H2 list:** ...
- **Main keyword density:** natural, roughly 1–2%, no stuffing

## Links
- **Internal links:** anchor text → related article
- **External links:** source → reason

## Structured data (JSON-LD)
```json
{
  "@context": "https://schema.org",
  "@type": "Article",
  "headline": "...",
  "description": "...",
  "datePublished": "YYYY-MM-DD",
  "author": { "@type": "Person", "name": "..." }
}
```
Add a `FAQPage` block with the questions from the "Frequently Asked Questions" section.

## Pre-publish checklist
- [ ] Main keyword is in the SEO title, H1, first 100 words, slug, meta description
- [ ] Only one H1
- [ ] Meta description is not cut off and does not duplicate another article
- [ ] At least 2 internal links and 1 authoritative external link
- [ ] Every image has alt text
- [ ] FAQ section is present
- [ ] Figures and facts are checked against sources
- [ ] Read aloud once to make sure the sentences sound natural
```

### Writing rules (summary)

- Title, meta description and slug must match the article's real content. Do not promise what the article does not deliver.
- Keep sentences short. Prefer "you can" over "the user is able to".
- Do not invent a byline. Leave the author as a placeholder unless the user gives a name.
- Dates: use the current date from the environment when writing dates in the JSON-LD.

## Step 4 — Save the files

1. Build `<name>` from the article title: lowercase, accents and diacritics removed, spaces and punctuation replaced with `-`, max ~60 characters. This is also the slug.
2. Create `blog/<name>/` at the project root (create `blog/` too if it doesn't exist). If that folder already exists, add a suffix `-2`, `-3`, …
3. Save the two files:
   - `blog/<name>/article.md` (the article)
   - `blog/<name>/seo.md` (the SEO brief)
4. Tell the user both file paths and give a 1–2 sentence summary: title, main keyword, word count.
5. Do not paste the whole article into the chat.
6. Briefly ask whether they want changes: tone, length, a different keyword, or a shorter social-friendly version.
