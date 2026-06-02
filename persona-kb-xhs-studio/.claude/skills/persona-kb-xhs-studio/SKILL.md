# persona-kb-xhs-studio

This workflow turns a person, a content source network, or a topic around a public thinker into a reusable local knowledge base and then into Chinese publishing assets.

## Use this workflow when

Use this workflow when the user wants to:

- build a knowledge base around a specific person or thinker
- discover whose ideas are worth turning into a knowledge base
- gather articles, podcasts, newsletters, videos, or private documents around a target person
- write a Chinese article in that person's thinking framework
- convert that article into Xiaohongshu card content and final image cards

## Fixed startup questions

At the beginning of a new job, ask these questions in order:

1. 你这次想做什么类型的内容？
2. 你想做谁的知识库内容？
3. 如果你不确定，我先给你推荐 5 个合适人物。
4. 你这次更偏向哪种风格？
5. 最终你要“文章”、“图文卡片”，还是“两者都要”？

If the user already answered one or more of these, do not repeat them.

## If the user does not know which person to choose

Use `references/persona-recommendation.md`.

Return about 5 candidates. For each candidate, include:

- who they are in one line
- why their idea system is suitable for a reusable knowledge base
- what source types are likely available
- what kind of content themes they are best for
- what visual style is likely the best match

Prefer a mixed set:

- creator / one-person-business
- AI / SaaS / entrepreneurship
- investor / thinker / strategist
- a small number of strong Chinese-language options when useful

## Source coverage

Support these source types:

- public articles and blogs
- newsletters and essays
- podcast pages and transcripts
- YouTube videos and transcripts
- user-provided URLs
- PDFs
- markdown, txt, docx
- Notion pages
- user local folders or notes

Follow `references/source-priority.md`.

## Output targets

Always try to produce two text outputs unless the user explicitly asks for only one:

- `article.md`
- `card-script.md`

### `article.md`

Purpose:

- a Chinese high-conviction article adapted from the target person's idea system
- not a literal translation
- not a neutral summary
- should preserve the person's worldview, priorities, frameworks, and recurring contrasts
- should feel publishable on Chinese creator platforms

Recommended length:

- 1500 to 3000 Chinese characters for the standard article

### `card-script.md`

Purpose:

- a card-by-card outline ready for HTML layout
- usually 4 to 6 pages
- cover hook first, CTA last
- inner pages should be concise, concrete, and conversion-oriented

## Workflow

### 1. Build or reuse the persona KB

- normalize the person's name into a slug
- if `workspace/personas/<slug>/` already exists, inspect the KB first
- only refresh missing or stale sources instead of rebuilding everything
- store raw material under `sources/raw/`
- store cleaned text under `sources/normalized/`
- store structured synthesis under `kb/`

### 2. Gather sources

Use the following sequence when relevant:

1. public web discovery
2. user-provided links or files
3. video / podcast transcript extraction
4. normalization and metadata indexing

### 3. Build structured knowledge files

Create or refresh:

- `timeline.md`
- `beliefs.md`
- `frameworks.md`
- `quotes.md`
- `topics.md`
- `source_index.json`

### 4. Write the article

Follow `references/writing-rules.md`.

Hard rules:

- preserve the person's intellectual DNA
- rewrite for Chinese publishing, not for academic fidelity
- sharpen structure, contrast, hooks, and usable takeaways
- do not fabricate factual claims, biographies, or quotes
- where a number is uncertain, do not pretend certainty
- use Chinese examples only if clearly presented as adaptation or analogy rather than as the original person's claimed example

### 5. Build the card script

Use `scripts/build_card_script.py` if useful, then improve manually.

Hard rules:

- page 1 must be a strong hook
- final page must contain a concrete CTA or clear next step
- middle pages must progress logically
- avoid filler motivational lines
- prefer numerical, structural, or contrastive phrasing when possible

### 6. Render cards if requested

Select style using `references/style-selection.md`.

Available styles:

- `geek-ops`
- `dankoe-warm`
- `editorial-news`
- `studio-random`

If style is unspecified, auto-match the strongest fit.

Templates are under `templates/`.

Export command:

```bash
node .claude/skills/persona-kb-xhs-studio/scripts/render_cards.mjs <input-html> <output-dir>
```

Fallback:

```bash
python3 .claude/skills/persona-kb-xhs-studio/scripts/render_cards.py <input-html> <output-dir>
```

## Output discipline

Keep job outputs grouped under:

```text
workspace/jobs/<job-id>/
```

Recommended files:

- `brief.json`
- `article.md`
- `card-script.md`
- `index.html`
- `cards/card_01.png`
- `cards/card_02.png`

Do not overwrite unrelated jobs.
