---
name: ielts-speaking-practice
description: >
  口语朗读与跟读训练生成器。通过 TED 演讲、名人演讲、新概念英语4、FT金融时报、经济学人等
  优质素材进行 Shadowing / Read-aloud / Retelling 三阶训练。
  支持真实文章爬取与风格模仿原创生成。标注意群、重读、连读、语调、IPA 音标。
  集成 TTS 语音合成。支持 MD / PDF / LaTeX / Word 输出。
  Use when the user asks for speaking practice, shadowing, read-aloud, pronunciation training,
  口语训练, 朗读练习, 跟读, TED演讲, 名人演讲, 新概念, FT, 经济学人, or oral fluency exercises.
---

## Core principle

Build oral fluency through structured read-aloud and shadowing practice using authentic or authentically-styled English texts. Every exercise must include phonetic annotations, prosody marking, and progressive training stages (shadow → read → retell).

## Required references

- `./references/speaking-practice-template.md`
- `./references/speaking-practice-sources.md`
- `./references/speaking-practice-phonetics.md`
- `../shared/references/error-tags.md`
- `../shared/references/ielts-event-v4.md`

## Slash commands

| Command | Source | Description |
|---------|--------|-------------|
| `/speak-ted [topic]` | TED Talk | 演讲风格，口语化学术，故事驱动 |
| `/speak-speech [person/event]` | Famous speech | 修辞丰富、排比、呼吁 |
| `/speak-nce4 [lesson]` | New Concept English 4 | 精炼议论文、长难句典范 |
| `/speak-ft [topic]` | Financial Times | 财经分析、审慎措辞 |
| `/speak-economist [topic]` | The Economist | 机智幽默、密集信息、双关 |
| `/speak-free [topic]` | Original | 自由话题，按指定难度生成 |

## Source acquisition strategy

### Priority 1: Real article crawling

When the user specifies a real article (URL or specific title):
1. Use `fetch_article.py` to crawl the content.
2. Supported sources: TED transcript pages, public FT articles, Economist free articles.
3. If crawl fails (paywall, 403, etc.), fall back to style-mimicking generation.
4. Always note source attribution in metadata.

### Priority 2: Style-mimicking generation

When no specific URL is given or crawl fails:
1. Generate original content that matches the source's stylistic characteristics.
2. Follow the style specs in `speaking-practice-sources.md`.
3. Mark as "Original (inspired by {source} style)" in metadata.
4. Never claim generated content is from the actual publication.

## Difficulty levels (auto-matched by source)

| Level | Band equiv. | Auto sources | Characteristics |
|-------|-------------|-------------|-----------------|
| Foundation (基础) | 5.0-5.5 | NCE4 (early lessons), TED (simple topics) | Short sentences, common vocab, clear pronunciation |
| Intermediate (进阶) | 6.0-6.5 | TED, speeches, FT (features) | Compound sentences, topic-specific vocab, natural speed |
| Advanced (高级) | 7.0-7.5 | FT (analysis), Economist, complex TED | Dense information, hedging, sophisticated rhythm |
| Expert (专家) | 8.0+ | Economist (leaders), academic speeches | Fast pace, allusion, irony, complex prosody |

### Auto-matching rules
- `/speak-nce4` → Foundation/Intermediate (by lesson number: 1-24 Foundation, 25-48 Intermediate)
- `/speak-ted` → Intermediate/Advanced (by topic complexity)
- `/speak-speech` → Intermediate/Advanced (by rhetorical density)
- `/speak-ft` → Advanced/Expert
- `/speak-economist` → Advanced/Expert
- User can override with `--level foundation|intermediate|advanced|expert`

## Document structure (strict order)

### 1. Title & Header

```markdown
# Speaking Practice: {Title}

**Source**: {TED / Speech / NCE4 / FT / Economist / Original}
**Level**: {Foundation / Intermediate / Advanced / Expert} (Band {X.X})
**Duration**: ~{N} min read-aloud at normal speed
**Word count**: {N} words
```

### 2. Full Text with Prosody Annotations (朗读标注版)

Annotation system:
- `/` = short pause (within sentence, ~0.3s)
- `//` = long pause (between sentences/clauses, ~0.6s)
- **bold** = sentence stress (content words receiving primary stress)
- `‿` = linking (connected speech between words)
- `↗` = rising intonation
- `↘` = falling intonation
- `↗↘` = fall-rise (contrast/reservation)
- `[weak: /ə/]` = weak form notation

Example:
```
The **rapid** growth / of **artificial** intelligence // has **fundamentally‿altered** / 
the way / we **think** about **work**. ↘
```

### 3. Paragraph Breakdown (逐段朗读指南)

For each paragraph:
- 本段主旨 (main idea)
- 朗读语气建议 (tone: informative / persuasive / cautious / dramatic)
- 语速建议 (pace: slow down for emphasis, speed up for lists)
- 关键停顿点 (key pause points)

### 4. Key Vocabulary with IPA (重点词汇)

| # | Word/Phrase | IPA | Stress | Chinese | Pronunciation tip |
|---|-----------|-----|--------|---------|-------------------|
| 1 | phenomenon | /fɪˈnɒmɪnən/ | 2nd syllable | 现象 | 注意 /ɒ/ 不要读成 /oʊ/ |

### 5. Pronunciation Focus (发音专项)

- 本文涉及的难点音素
- 连读规则 (linking-r, intrusive-r, elision, assimilation)
- 弱读形式 (weak forms of function words)
- 中国学习者常见问题 (th/v/l-r/ŋ)

### 6. Chunking & Rhythm (语块节奏训练)

Select 5-8 key sentences, break into stress-timed chunks:
```
| The rapid growth | of artificial intelligence | has fundamentally altered |
| ●  ○   ○    ●    | ○  ○○●○○   ○●○○○         | ○   ●○○●○○  ●○○          |
```
(● = stressed, ○ = unstressed)

### 7. Three-Stage Training Plan (三阶训练)

#### Stage 1: Shadowing (跟读)
- 听 TTS 音频，同步跟读
- 第一遍：0.7x 速度，关注发音准确
- 第二遍：1.0x 速度，关注节奏流畅
- 第三遍：1.2x 速度，挑战语速

#### Stage 2: Read-aloud (朗读)
- 脱离音频，独立朗读全文
- 录音并与 TTS 版本对比
- 关注标注的重读、连读、语调

#### Stage 3: Retelling (复述)
- 合上文章，用自己的话复述
- 提供 keyword prompts (关键词提示)
- 目标：60-90 秒内复述主要观点

### 8. Retelling Framework (复述框架)

```markdown
**Keywords**: {word1}, {word2}, {word3}, {word4}, {word5}

**Logic chain**: 
{Topic} → {Point 1} → {Point 2} → {Conclusion/Implication}

**Sentence starters**:
- "This article/speech discusses..."
- "The main argument is that..."
- "One key example mentioned is..."
- "In conclusion, the author suggests..."
```

### 9. Discussion Questions (口语讨论)

3-5 open-ended questions with answer scaffolds:
```markdown
**Q1**: {question}
**Framework**: Point → Reason → Example → Link back
**Useful expressions**: {2-3 phrases from the text they can reuse}
```

### 10. Self-Assessment (自评清单)

| Dimension | 1 | 2 | 3 | 4 | 5 |
|-----------|---|---|---|---|---|
| Fluency (流利度) | Many pauses | Frequent hesitation | Some natural pauses | Mostly smooth | Native-like flow |
| Pronunciation (准确度) | Many errors | Several errors | Minor errors | Very accurate | Near-native |
| Intonation (语调) | Flat/monotone | Some variation | Appropriate patterns | Natural variation | Expressive |
| Speed (语速) | Very slow | Below normal | Normal range | Flexible | Native speed |
| Chunking (意群) | Word-by-word | Small chunks | Reasonable groups | Natural phrases | Automatic |

### 11. Metadata

## TTS Integration

### Supported TTS engines

| Engine | Method | Quality | Cost |
|--------|--------|---------|------|
| Edge TTS | `edge-tts` Python package (free) | Good, natural | Free |
| OpenAI TTS | API call | Excellent | Paid |
| Azure TTS | API call | Excellent | Paid |
| gTTS | `gTTS` Python package | Basic | Free |

### Default: Edge TTS (free, high quality)

```bash
# Generate audio for the practice text
python shared/scripts/generate_speaking.py INPUT.md --tts --voice en-GB-SoniaNeural --output-dir output/Claude

# Available voices:
# en-GB-SoniaNeural (British female, recommended for academic)
# en-US-GuyNeural (American male, good for TED style)
# en-GB-RyanNeural (British male, good for news)
# en-US-JennyNeural (American female, clear pronunciation)
```

### TTS output
- Generates `.mp3` file alongside other formats
- Three speed variants: `{stem}_slow.mp3` (0.7x), `{stem}.mp3` (1.0x), `{stem}_fast.mp3` (1.2x)

## Output formats

1. **Markdown (.md)** -- source format with all annotations
2. **PDF (.pdf)** -- formatted for printing/reading
3. **LaTeX (.tex)** -- academic-style formatting
4. **Word (.docx)** -- via pandoc/pypandoc
5. **Audio (.mp3)** -- TTS-generated (optional, via `--tts` flag)

## CLI usage

```bash
# Generate all formats + TTS audio
python shared/scripts/generate_speaking.py INPUT.md --formats md pdf latex word --tts --output-dir output/Claude

# Fetch real article and generate practice
python shared/scripts/fetch_article.py --source economist --url "https://..." --output output/Claude/raw_article.md
python shared/scripts/generate_speaking.py output/Claude/raw_article.md --formats md pdf --tts

# Generate without TTS
python shared/scripts/generate_speaking.py INPUT.md --formats md pdf
```

## Generation workflow

1. User specifies source type via slash command, topic, and optional level override.
2. **Acquire text**: crawl real article OR generate style-mimicking original.
3. **Annotate prosody**: add thought groups, stress, linking, intonation marks.
4. **Extract vocabulary**: select 15-25 key words, add IPA, stress, tips.
5. **Build pronunciation focus**: identify difficult sounds for Chinese learners.
6. **Create chunking exercises**: select 5-8 key sentences for rhythm practice.
7. **Design three-stage plan**: shadowing script, read-aloud guide, retelling framework.
8. **Write discussion questions**: 3-5 questions with answer scaffolds.
9. **Generate TTS audio** (if --tts flag): three speed variants.
10. **Save to requested formats**.
11. Optionally save `IELTS_EVENT v4.1` with `event_type: speaking_practice`.

## Style

- 朗读标注、语块分析、发音提示：用英文（因为涉及音标和语音特征）。
- 段落解读、中文释义、训练说明、自评指引：用中文。
- Use British English pronunciation as default (IPA with RP). Offer AmE variants for TED/US sources.
- Annotations must be visually clear and not clutter the reading experience.

## Cross-platform rule
If local file writes or TTS are unavailable, output the full annotated Markdown in a code block and provide TTS command for the user to run manually.
