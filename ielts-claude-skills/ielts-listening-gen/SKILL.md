---
name: ielts-listening-gen
description: >
  IELTS 听力训练材料生成器。生成完整 Section 1-4 听力练习，包含音频脚本(transcript)、题目、
  答案、精听标注、干扰项解析、同义替换链、精听任务。支持多角色 TTS 音频生成。
  支持 MD / PDF / LaTeX / Word / MP3 输出。
  Use when the user asks to generate listening practice, 听力训练, 听力模拟题, dictation,
  精听, 听写, Section 1/2/3/4, listening exercises, or mock listening test.
---

## Core principle

Generate exam-realistic listening materials with authentic distractor mechanisms. Every exercise must include at least one self-correction, one paraphrase gap, and one attractive-but-wrong answer per section. Transcripts must read like natural spoken English, not written prose.

## Required references

- `./references/listening-gen-template.md`
- `./references/listening-gen-scenarios.md`
- `./references/listening-gen-distractors.md`
- `../shared/references/listening-question-types.md`
- `../shared/references/error-tags.md`
- `../shared/references/ielts-event-v4.md`

## Slash commands

| Command | Section | Description |
|---------|---------|-------------|
| `/listen-s1 [topic]` | Section 1 | 日常对话：填表/预约/注册 (10 questions) |
| `/listen-s2 [topic]` | Section 2 | 独白/对话：地图/多选/配对 (10 questions) |
| `/listen-s3 [topic]` | Section 3 | 学术讨论：观点匹配/多选 (10 questions) |
| `/listen-s4 [topic]` | Section 4 | 学术讲座：填空/选择 (10 questions) |
| `/listen-full [topic]` | Full test | 完整 4 Section 模拟卷 (40 questions) |
| `/listen-dictation [level]` | N/A | 精听听写专项（单句/段落/信号捕捉） |

## Section specifications

### Section 1: Everyday social context

- **Speakers**: 2 (enquirer + service provider)
- **Scenario**: booking, registration, enquiry, complaint, arrangement
- **Question types**: form/note/table completion (max 3 words or a number)
- **Traps**: spelling (names/addresses), numbers (phone/dates/prices), self-correction
- **Duration**: ~5 min audio
- **Word count** (transcript): 600-800 words

### Section 2: Everyday social context (monologue/guided tour)

- **Speakers**: 1-2 (guide, announcer, or dialogue)
- **Scenario**: orientation, tour, facility description, event information
- **Question types**: map/plan labelling, multiple choice, matching, sentence completion
- **Traps**: direction confusion, similar locations, option elimination
- **Duration**: ~5 min audio
- **Word count**: 600-800 words

### Section 3: Educational/training context

- **Speakers**: 2-3 (students + tutor discussing assignment/project)
- **Scenario**: tutorial discussion, project planning, research review
- **Question types**: multiple choice, matching (who said what), sentence completion
- **Traps**: opinion shifts ("I thought X but now I think Y"), speaker attribution, agreement/disagreement
- **Duration**: ~6 min audio
- **Word count**: 800-1000 words

### Section 4: Academic monologue

- **Speakers**: 1 (lecturer)
- **Scenario**: academic lecture on science, history, environment, psychology, etc.
- **Question types**: note/summary completion, multiple choice, sentence completion
- **Traps**: dense paraphrase, sustained attention, hedging language, rapid information
- **Duration**: ~6 min audio
- **Word count**: 800-1000 words

## Document structure (strict order)

### Per-section output:

1. **Section Header** (section number, scenario description, question types)
2. **Questions** (题目卷 -- no answers, formatted like real exam paper)
3. **Full Transcript** (完整脚本, speaker labels, natural spoken style)
4. **Annotated Transcript** (精听标注版)
   - `[ANSWER: Q{n}]` = answer location
   - `[DISTRACTOR: Q{n}]` = distractor that leads to wrong answer
   - `[CORRECTION]` = self-correction signal
   - `[PARAPHRASE: "{question wording}" → "{audio wording}"]` = synonym link
   - `[SPELLING TRAP]` / `[NUMBER TRAP]` = specific trap
   - `[OPINION SHIFT]` = stance change
5. **Answer Key** (答案 + 原文定位句)
6. **Distractor Analysis** (逐题干扰项解析)
   - 每题：正确答案 / 干扰答案 / 为什么有吸引力 / 纠正信号在哪
7. **Intensive Listening Tasks** (精听任务)
   - Task A: 听写指定段落 (dictation)
   - Task B: 标出纠正信号位置 (signal detection)
   - Task C: 同义替换匹配 (paraphrase matching)
8. **Key Vocabulary** (听力核心词汇 + 发音)
9. **Metadata**

## Distractor design rules

Every section MUST include:

| Mechanism | Minimum per section | How to implement |
|-----------|-------------------|------------------|
| Self-correction | 2 | Speaker says wrong info, then corrects: "It's on Monday... actually no, Tuesday" |
| Attractive-but-wrong | 3 | Mention plausible answer before/after the real one |
| Paraphrase gap | 3 | Question uses different words from audio |
| Number/spelling trap | 2 (S1 must have 3+) | Similar-sounding numbers or tricky spelling |
| Opinion shift | 2 (S3 must have 3+) | Speaker changes stance mid-conversation |
| Multiple speaker confusion | 1 (S3 only) | Need to identify WHO holds which opinion |

## Transcript style guide

Transcripts must sound like **natural spoken English**, not written prose:

- Use contractions: "I'll", "don't", "we've"
- Include filler words (sparingly): "um", "well", "you know", "I mean"
- Include false starts: "I think we should... no, actually, let's..."
- Use informal grammar where appropriate: "There's two options"
- Include discourse markers: "right", "so", "anyway", "the thing is"
- S1/S2: casual/semi-formal register
- S3: informal academic (student chat)
- S4: formal academic (lecture style, fewer fillers)

## Difficulty levels

| Level | Band | Audio speed | Trap density | Paraphrase complexity |
|-------|------|-------------|--------------|----------------------|
| Foundation | 5.0-5.5 | Slow, clear pauses | Low (1-2 per section) | Simple synonyms |
| Intermediate | 6.0-6.5 | Normal | Medium (3-4 per section) | Common paraphrases |
| Advanced | 7.0-7.5 | Fast, natural overlaps | High (5-6 per section) | Complex restructuring |
| Expert | 8.0+ | Fast + accent variation | Very high (6+ per section) | Abstract/idiomatic |

### Auto-matching
- `/listen-s1` → Foundation-Intermediate (by topic familiarity)
- `/listen-s2` → Intermediate (map/spatial = inherently harder)
- `/listen-s3` → Intermediate-Advanced (opinion tracking)
- `/listen-s4` → Advanced-Expert (academic density)
- Override with `--level foundation|intermediate|advanced|expert`

## TTS Audio generation

### Multi-voice setup

| Role | Voice (Edge TTS) | Accent |
|------|-----------------|--------|
| Narrator (instructions) | en-GB-LibbyNeural | British neutral |
| Speaker A (female) | en-GB-SoniaNeural | British female |
| Speaker B (male) | en-GB-RyanNeural | British male |
| Speaker C (female alt) | en-AU-NatashaNeural | Australian female |
| Speaker D (male alt) | en-US-GuyNeural | American male |
| Lecturer (S4) | en-GB-RyanNeural | British male (formal) |

### Audio structure

```
[Narrator] "Section 1. You will hear a conversation between..."
[pause 3s]
[Narrator] "First, look at questions 1 to 5."
[pause 20s]
[Narrator] "Now listen carefully and answer questions 1 to 10."
[pause 2s]
[Speaker A] "Good morning, Riverside Hotel, how can I help?"
[Speaker B] "Hi, I'd like to book a room for next weekend..."
...
[Narrator] "That is the end of Section 1."
```

### Speed variants
- Normal: standard TTS rate
- Slow: -25% rate (for intensive listening / dictation)

## Dictation mode (`/listen-dictation`)

| Type | Description | Format |
|------|-------------|--------|
| Sentence dictation | 10 individual sentences, play twice | Audio + blank answer sheet |
| Gap-fill dictation | Paragraph with blanks, fill while listening | Audio + gapped transcript |
| Signal detection | Mark where correction/shift signals appear | Audio + timestamp checkboxes |
| Number sprint | Rapid sequence of numbers/dates/prices | Audio + answer grid |
| Paraphrase match | Listen and match to written synonyms | Audio + matching table |

## Output formats

1. **Markdown (.md)** -- full document (transcript + questions + analysis)
2. **PDF (.pdf)** -- two versions: question paper (no answers) + teacher's copy (with analysis)
3. **Word (.docx)** -- same two versions
4. **LaTeX (.tex)** -- standalone document
5. **Audio (.mp3)** -- multi-voice TTS with narrator instructions + pauses
6. **Audio slow (.mp3)** -- reduced speed for intensive listening

## CLI usage

```bash
# Generate Section 1 with audio
python shared/scripts/generate_listening.py INPUT.md --formats md pdf word --tts --output-dir output/

# Generate full test
python shared/scripts/generate_listening.py full_test.md --formats md pdf --tts --output-dir output/

# Dictation mode
python shared/scripts/generate_listening.py dictation.md --formats md --tts --tts-mode dictation --output-dir output/
```

## Generation workflow

1. User specifies: section (s1/s2/s3/s4/full), topic (optional), level, output formats.
2. Generate scenario and speaker profiles.
3. Write transcript with natural spoken features + embedded traps.
4. Design questions based on the transcript (answers derivable from audio only).
5. Annotate transcript with distractor/answer/paraphrase markers.
6. Write distractor analysis for each question.
7. Create intensive listening tasks.
8. Generate TTS audio (multi-voice if dialogue, single voice if monologue).
9. Save to requested formats.
10. Optionally save `IELTS_EVENT v4.1` with `event_type: listening_practice`.

## Style

- 题目、答案、脚本：英文。
- 干扰项解析、精听任务说明、词汇解释：中文。
- Transcripts: natural spoken British English (default). Support AU/US accents in advanced/expert.
- Questions formatted exactly like official IELTS exam paper layout.

## Cross-platform rule
If TTS or local file writes are unavailable, output the full Markdown + provide the TTS command for the user to run.
