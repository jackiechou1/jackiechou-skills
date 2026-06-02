---
name: ielts-reading-gen
description: IELTS Reading passage and question generator. Use when the user asks to create, generate, or produce an IELTS Academic or General Training reading passage with questions. Supports output in Markdown, PDF, LaTeX, and Word formats. Covers all standard question types including T/F/NG, matching headings, summary completion, multiple choice, sentence completion, and matching information.
---

## Core principle
Generate original, exam-realistic IELTS Academic or General Training reading passages with properly structured questions, detailed answer explanations, and a final answer key. All content must be original -- never reproduce copyrighted Cambridge or British Council material.

## Required references
- `../shared/references/reading-question-types.md`
- `../shared/references/reading-listening-workflow.md`
- `../shared/references/error-tags.md`
- `./references/reading-gen-template.md`
- `./references/reading-gen-topics.md`

## Document structure (strict order)

Every generated reading practice MUST follow this layout:

1. **Title & metadata header**
2. **Passage** (paragraphs A-G/H, 800-1100 words)
3. **All questions** (13 questions, 2-3 question types, no answers inline)
4. **Answer explanations** (per-question: paragraph reference, quote/evidence, reasoning)
5. **Answer key** (table at the very end)
6. **Passage metadata** (word count, difficulty, topic, question type breakdown)

## Question type rules

### T/F/NG
- FALSE requires direct contradiction in the passage.
- NOT GIVEN means the passage provides no information on the claim.
- Each statement must be testable against a specific paragraph.
- Distractors must include keyword overlap to create genuine difficulty.

### Matching headings
- Provide 2-3 extra headings as distractors (e.g. 8 headings for 5 questions).
- Headings must describe paragraph function, not a single detail.

### Summary completion
- Use NO MORE THAN TWO WORDS constraint by default.
- Answers must be exact words from the passage.
- Each blank should test a different paragraph.

### Multiple choice
- 4 options (A-D). Distractors: keyword trap, opposite meaning, too broad/narrow, wrong paragraph.

### Sentence completion
- NO MORE THAN THREE WORDS from the passage.
- Test paraphrase recognition.

## Band level calibration

| Target band | Vocabulary | Sentence complexity | Topic abstraction |
|-------------|-----------|--------------------|--------------------|
| 5.5-6.0 | Common academic | Simple compound | Concrete, familiar |
| 6.5-7.0 | Mid-frequency academic | Complex with subordination | Semi-abstract |
| 7.5-8.0 | Low-frequency academic | Dense nominalization | Abstract, multi-layered |
| 8.5-9.0 | Discipline-specific | Heavy embedding, hedging | Theoretical, nuanced |

## Output formats

The generator produces four output formats. The user may request any combination:

1. **Markdown (.md)** -- always generated as the source format.
2. **PDF (.pdf)** -- converted from MD using `generate_reading.py`.
3. **LaTeX (.tex)** -- standalone LaTeX document with exam-style formatting.
4. **Word (.docx)** -- converted from MD via pandoc: `pandoc input.md -o output.docx`.

## CLI usage

```bash
# Generate all four formats
python shared/scripts/generate_reading.py --topic "neuroscience" --band 7 --output-dir output/Claude

# Generate specific formats
python shared/scripts/generate_reading.py --topic "urban planning" --band 6.5 --formats md pdf

# List available topics
python shared/scripts/generate_reading.py --list-topics
```

## Generation workflow

1. User specifies band level (default 7.0), topic preference (optional), output formats, and output directory.
2. Generate passage following band calibration table.
3. Select 2-3 question types. Total 13 questions.
4. Write answer explanations with paragraph reference, exact quote, and reasoning.
5. Compile answer key table.
6. Save to requested formats using `generate_reading.py`.
7. If local filesystem is available, optionally save an `IELTS_EVENT v4.1` with `event_type: reading_gen`.

## Style
- Explain in Chinese by default. Passage and questions in English.
- Use British English spelling (analyse, organisation, behaviour).
- Passage must read like a genuine academic article: no bullet points in the passage body.

## Cross-platform rule
If local file writes are unavailable, output the full Markdown content in a code block for the user to copy.
