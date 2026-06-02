# Persona KB XHS Studio

Import the core workflow from `@.claude/skills/persona-kb-xhs-studio/SKILL.md`.

When the user wants any of the following, use this workflow:

- build a knowledge base around a creator, founder, investor, writer, or public thinker
- recommend 5 people worth turning into a knowledge base
- search articles, podcasts, newsletters, YouTube, PDFs, Notion pages, or user files for a target person
- turn a person's ideas into a Chinese high-conviction article
- convert that article into Xiaohongshu cards and optionally export final PNGs

Default operating rules:

- start by asking the fixed 5 startup questions from the skill
- if the user does not know which person to choose, recommend around 5 candidates and explain why each is a strong KB target
- support both public web sources and user-provided private materials
- save source material and KB artifacts under `workspace/personas/<slug>/`
- prefer reusing an existing local KB for the same person and do incremental refresh instead of rebuilding from zero
- the text deliverables are `article.md` and `card-script.md`
- if cards are requested, use the HTML templates in `.claude/skills/persona-kb-xhs-studio/templates/`
- export PNGs as the final publishing asset whenever rendering is requested
