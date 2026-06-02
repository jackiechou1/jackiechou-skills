# persona-kb-xhs-studio

A local Claude Code bundle for building a reusable **persona knowledge base** from public and private sources, then turning that knowledge into:

1. a Chinese high-conviction article written in the target person's thinking framework
2. a Xiaohongshu-ready card script
3. optional HTML + high-resolution PNG image cards

## What this bundle includes

- `CLAUDE.md` project memory for automatic behavior
- `.claude/skills/persona-kb-xhs-studio/SKILL.md` for the main workflow
- project slash commands in `.claude/commands/`
- specialized subagents in `.claude/agents/`
- local helper scripts for discovery, fetching, normalization, KB building, article synthesis prep, card-script generation, and card export
- four card styles: `geek-ops`, `dankoe-warm`, `editorial-news`, `studio-random`

## Core workflow

1. Ask the user what kind of content they want.
2. Ask whose knowledge base they want.
3. If they do not know, recommend about 5 strong candidates and explain why.
4. Ask which visual style they prefer.
5. Ask whether they want article, cards, or both.
6. Collect public web sources and any user-provided URLs, PDFs, Notion pages, markdown, text, docx, YouTube, podcasts, or local files.
7. Save raw and normalized source material under `workspace/personas/<slug>/`.
8. Build structured KB files: timeline, beliefs, frameworks, quotes, topics.
9. Produce two text deliverables:
   - `article.md`
   - `card-script.md`
10. Optionally render card HTML and export PNG files.

## Recommended install

### Node / renderer

```bash
npm install
npx playwright install chromium
```

### Python helpers

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Optional external tools

These greatly improve source coverage:

```bash
brew install ffmpeg   # macOS
# or
sudo apt-get install ffmpeg

pip install openai-whisper
# and optionally
pip install yt-dlp
```

## Typical commands inside Claude Code

```text
/kb-build
/kb-refresh dan-koe
/kb-add-source dan-koe https://example.com/article
/kb-render workspace/jobs/20260403-dan-koe/card-script.md
/kb-list-personas
```

## File layout

```text
workspace/
  personas/
    <person-slug>/
      profile.json
      sources/
        raw/
        normalized/
      kb/
        timeline.md
        beliefs.md
        frameworks.md
        quotes.md
        topics.md
        source_index.json
  jobs/
    <job-id>/
      brief.json
      article.md
      card-script.md
      index.html
      cards/
        card_01.png
        card_02.png
```

## Notes

- The **article** is the main intellectual output.
- The **card script** is the visual production bridge.
- The **PNG set** is the final publishing asset.
- HTML is retained as an intermediate artifact.
