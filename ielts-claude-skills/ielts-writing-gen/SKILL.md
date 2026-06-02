---
name: ielts-writing-gen
description: >
  IELTS Writing题目与范文生成器。用于生成 Task 1（小作文：图表/地图/流程图）、Task 2（大作文：观点/讨论/问题解决/优缺点/双问题）以及 Essay 写作练习。
  包含题目、写作思路、分段范文、考官视角评分解析、错误标签、重写任务。
  支持 MD / PDF / LaTeX / Word 四种输出格式。
  Use when the user asks to generate, create, or produce IELTS writing prompts, model answers, Task 1 reports, Task 2 essays, writing practice materials, or essay outlines.
---

## Core principle

Generate exam-realistic IELTS writing prompts with structured model answers, band-level calibration, examiner-perspective scoring commentary, and actionable rewrite tasks. All content must be original. Never reproduce copyrighted material.

## Required references

- `../shared/references/writing-band-descriptors.md`
- `../shared/references/writing-task1-workflows.md`
- `../shared/references/writing-task2-workflows.md`
- `../shared/references/writing-workflow.md`
- `../shared/references/error-tags.md`
- `../shared/references/ielts-event-v4.md`
- `./references/writing-gen-template.md`
- `./references/writing-gen-prompts.md`
- `./references/writing-gen-sample-answers.md`

## Supported task types

### Task 1 -- Academic (小作文)

| Sub-type | Description | Key skill tested |
|----------|-------------|------------------|
| line | Trend over time | describe change, compare endpoints |
| bar | Category comparison | group, rank, compare |
| pie | Proportion | percentage language, dominance |
| table | Multi-variable data | select, compare, synthesise |
| map | Spatial change | before/after, location language |
| process | Stages/cycle | sequence, passive voice, purpose |
| mixed | Two chart types | synthesis across data sources |

### Task 1 -- General Training (书信)

| Sub-type | Tone | Example scenario |
|----------|------|------------------|
| formal | Professional | complaint, application, request |
| semi-formal | Polite neutral | landlord, colleague, official |
| informal | Friendly | invitation, apology, thanks |

### Task 2 -- Academic & GT (大作文)

| Sub-type | Key question | Structural requirement |
|----------|-------------|----------------------|
| opinion | To what extent do you agree or disagree? | Clear position throughout |
| discussion | Discuss both views and give your opinion | Both sides + own position |
| advantages-disadvantages | Do advantages outweigh disadvantages? | Comparative judgement |
| problem-solution | What are the causes/problems and solutions? | Matched cause-solution pairs |
| two-part | Two direct questions | Answer both explicitly |

### Essay (拓展写作练习)

Standalone argumentative or expository essay practice. Not bound to IELTS format. Used for:
- 学术写作基础训练
- 论点展开练习
- 段落逻辑链训练 (claim -> reason -> example -> result)

## Document structure (strict order)

Every generated writing practice MUST follow this layout:

1. **Title & task type header**
2. **Prompt** (the writing question, with data description or chart reference for Task 1)
3. **Writing guide** (思路分析: outline, key points, paragraph plan)
4. **Model answer** (分段范文: labelled paragraphs with word count)
5. **Scoring commentary** (考官视角评分解析: TR/TA, CC, LR, GRA with evidence)
6. **Key expressions** (高分表达: 10-15 useful phrases extracted from the model, with Chinese explanation)
7. **Common mistakes** (常见错误: 3-5 typical errors at this band level with corrections)
8. **Rewrite task** (重写任务: one focused task for the learner)
9. **Answer metadata** (word count, band, task type)

## Band level calibration

| Target band | TR/TA focus | CC pattern | LR range | GRA control |
|-------------|-----------|-----------|---------|------------|
| 5.5-6.0 | Relevant but thin | Mechanical progression | Adequate, repetitive | Mix of simple/complex with errors |
| 6.5-7.0 | Clear position, developed | Logical, cohesive | Flexible topic vocab | Frequent error-free complex sentences |
| 7.5-8.0 | Well-developed, nuanced | Skilful paragraphing | Sophisticated, precise | Wide range with rare errors |
| 8.5-9.0 | Fully extended, compelling | Effortless progression | Expert-level collocation | Full flexibility, negligible errors |

## Model answer specifications

### Task 1
- Word count: 170-190 words (Band 6-7), 180-210 (Band 7.5+)
- Structure: Overview first, then 2 detail paragraphs
- Must include: overview, key features, comparisons, data support
- Must NOT: list every number, miss the overview, describe mechanically

### Task 2
- Word count: 270-290 words (Band 6-7), 280-320 (Band 7.5+)
- Structure: Introduction (2-3 sentences) + 2 body paragraphs + conclusion
- Each body paragraph: claim -> reason -> example -> result
- Must include: clear position, developed ideas, specific examples
- Must NOT: use memorised templates, give unsupported opinions, copy prompt wording

### Essay
- Word count: 300-500 words
- Structure: flexible (3-5 paragraphs)
- Focus: argument development and paragraph-level logic

## Scoring commentary format

```markdown
## Scoring Commentary (考官视角)

**Estimated band: X.0-X.5 | Confidence: medium/high**

| Criterion | Score | Evidence | Improvement priority |
|-----------|-------|----------|---------------------|
| TR/TA | X | "quote from model" -- why this meets/falls short of band | ... |
| CC | X | "quote" -- cohesion analysis | ... |
| LR | X | "quote" -- collocation/range analysis | ... |
| GRA | X | "quote" -- structure/accuracy analysis | ... |

### Primary blocker
{criterion}: {specific issue}

### What pushes this to Band X
1. {strength 1}
2. {strength 2}
3. {strength 3}
```

## Output formats

1. **Markdown (.md)** -- always generated as the source format.
2. **PDF (.pdf)** -- converted from MD using `generate_writing.py`.
3. **LaTeX (.tex)** -- standalone LaTeX with exam-style formatting.
4. **Word (.docx)** -- converted via pandoc/pypandoc.

## CLI usage

```bash
# Task 2 opinion essay, Band 7
python shared/scripts/generate_writing.py INPUT.md --formats md pdf latex word --output-dir output/Claude

# The script converts an existing MD to other formats (same as generate_reading.py).
# Content generation is done by the AI following this SKILL.md.
```

## Generation workflow

1. User specifies: task type (task1/task2/essay), sub-type, band level (default 7.0), topic (optional), output formats, output directory.
2. Generate prompt following exam conventions.
3. Write writing guide (思路分析) in Chinese.
4. Write model answer at specified band level.
5. Write scoring commentary with evidence.
6. Extract key expressions with Chinese explanations.
7. List common mistakes with corrections.
8. Assign one rewrite task.
9. Save to requested formats.
10. Optionally save `IELTS_EVENT v4.1` with `event_type: writing_gen`.

## Style

- 思路分析、评分解析、高分表达解释、常见错误解释：用中文。
- Prompt、model answer、key expressions (English part)、scoring evidence quotes：用英文。
- Use British English spelling (analyse, organisation, behaviour).
- Model answer must read like a genuine student essay at the target band -- not a textbook example.

## Cross-platform rule
If local file writes are unavailable, output the full Markdown content in a code block for the user to copy.
