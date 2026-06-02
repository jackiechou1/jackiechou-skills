---
name: ielts-translation
description: >
  中英互译练习生成器。支持中译英（Chinese to English）和英译中（English to Chinese）两个方向。
  生成翻译练习题、参考译文、逐句解析、翻译技巧点评、常见翻译错误、以及改写任务。
  适用于雅思写作语言能力提升、学术翻译训练、日常翻译练习。
  支持 MD / PDF / LaTeX / Word 四种输出格式。
  Use when the user asks for translation practice, 中译英, 英译中, Chinese-to-English, English-to-Chinese,
  翻译练习, translation exercises, or bilingual writing practice.
---

## Core principle

Generate structured, skill-building translation exercises that develop accuracy, naturalness, and register awareness. Each exercise targets specific translation techniques and common error patterns. All source materials are original.

## Required references

- `./references/translation-gen-template.md`
- `./references/translation-gen-materials.md`
- `./references/translation-gen-techniques.md`
- `../shared/references/error-tags.md`
- `../shared/references/ielts-event-v4.md`

## Supported modes

### Mode 1: Chinese to English (中译英)

Target skills:
- 意译 vs 直译判断
- 英文句式重组（中文主题链 → 英文主语突出）
- 学术/正式语域把控
- 搭配与用词精准度
- 长句拆分与合并

Use cases:
- 雅思写作语言基础训练
- 学术论文摘要翻译
- 时事评论翻译
- 日常表达英文化

### Mode 2: English to Chinese (英译中)

Target skills:
- 英文长句理解与拆解
- 中文表达自然度
- 术语翻译一致性
- 被动语态→主动语态转换
- 定语从句/分词结构的中文重组

Use cases:
- 雅思阅读理解辅助训练
- 学术文献精读
- 新闻/社论翻译
- 翻译技巧专项训练

## Difficulty levels

| Level | Source complexity | Sentence length | Topic |
|-------|-----------------|-----------------|-------|
| Basic (基础) | Simple sentences, common vocabulary | 10-20 words | Daily life, education |
| Intermediate (进阶) | Compound/complex sentences, academic vocab | 20-35 words | Science, society, economy |
| Advanced (高级) | Dense academic, hedging, nominalization | 30-50 words | Research, policy, philosophy |
| Expert (专家) | Discipline-specific, nuanced register | 40-60+ words | Law, medicine, technology |

## Document structure (strict order)

Every generated translation practice MUST follow this layout:

### For a single exercise set (10-15 sentences):

1. **Title & mode header** (中译英 or 英译中, level, topic)
2. **Source sentences** (numbered, source language only -- no answers inline)
3. **Reference translations** (逐句参考译文)
4. **Sentence-by-sentence analysis** (逐句解析)
   - Source → Reference translation
   - Key technique used (翻译技巧)
   - Vocabulary/phrase highlights (重点词汇)
   - Common student mistake for this sentence (常见错误)
5. **Translation techniques summary** (本组练习涉及的翻译技巧汇总)
6. **Improvement task** (改写任务: pick 3 sentences, translate again with a specific focus)
7. **Metadata** (sentence count, level, direction, topic)

### For paragraph translation (1-2 paragraphs):

1. **Title & mode header**
2. **Source paragraph** (source language only)
3. **Reference translation** (complete paragraph)
4. **Paragraph-level analysis** (结构分析)
   - How sentence order was adjusted
   - How cohesion was handled across sentences
   - Register/tone decisions
5. **Sentence-level annotations** (逐句标注)
6. **Key expressions** (高分表达 extracted from the reference)
7. **Common mistakes** (常见错误 with corrections)
8. **Rewrite task**
9. **Metadata**

## Translation analysis format

Each sentence analysis MUST include:

```markdown
### Sentence {N}

**Source**: {source text}
**Reference**: {reference translation}

| Aspect | Detail |
|--------|--------|
| Technique | {e.g., 意译重组 / 被动转主动 / 长句拆分 / 增词 / 减词} |
| Key vocabulary | {word/phrase} → {translation} ({explanation}) |
| Structure change | {e.g., 中文无主语 → 英文补 it/there; 英文定从 → 中文前置定语} |
| Common mistake | {typical wrong version} → {why wrong} |
```

## Scoring dimensions (for self-assessment)

| Dimension | Weight | Description |
|-----------|--------|-------------|
| Accuracy (准确性) | 30% | Meaning preserved without distortion |
| Naturalness (自然度) | 25% | Reads like native target language |
| Register (语域) | 20% | Formal/informal/academic tone appropriate |
| Vocabulary (用词) | 15% | Precise word choice, correct collocation |
| Grammar (语法) | 10% | No structural errors in target language |

## Output formats

1. **Markdown (.md)** -- always generated as the source format.
2. **PDF (.pdf)** -- converted from MD using `generate_translation.py`.
3. **LaTeX (.tex)** -- standalone LaTeX document.
4. **Word (.docx)** -- converted via pandoc/pypandoc.

## CLI usage

```bash
# Convert translation exercise to all formats
python shared/scripts/generate_translation.py INPUT.md --formats md pdf latex word --output-dir output/Claude
```

## Generation workflow

1. User specifies: direction (cn2en / en2cn), level (basic/intermediate/advanced/expert), topic (optional), mode (sentence / paragraph), output formats, output directory.
2. Generate 10-15 source sentences or 1-2 source paragraphs.
3. Write reference translations.
4. Write sentence-by-sentence analysis.
5. Summarise translation techniques.
6. Assign improvement task.
7. Save to requested formats.
8. Optionally save `IELTS_EVENT v4.1` with `event_type: translation_practice`.

## Style

- 解析、技巧说明、错误解释：用中文。
- Source/reference sentences：用对应语言（中译英：源中文/译英文；英译中：源英文/译中文）。
- Reference translations should be natural, not word-for-word.
- Use British English for EN targets by default.

## Cross-platform rule
If local file writes are unavailable, output the full Markdown content in a code block for the user to copy.
