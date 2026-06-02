# Reading Generation Template v1.0

## Markdown document structure

The generated `.md` file MUST contain exactly these sections in order:

```
# IELTS Academic Reading Practice

**Passage: {title}**

---

## Paragraph A
{paragraph text}

## Paragraph B
...

---

## Questions 1-13

### Questions 1-N: {Type Name}

{instructions}

{questions without answers}

---

### Questions X-Y: {Type Name}

{instructions}

{questions without answers}

---

### Questions Z-13: {Type Name}

{instructions}

{questions without answers}

---

## Answer Explanations

### Questions 1-N: {Type Name}

- **Q1 ({answer})**: {paragraph ref}: "{exact quote}". {reasoning}.
- **Q2 ({answer})**: ...

### Questions X-Y: {Type Name}

- **QX**: ...

### Questions Z-13: {Type Name}

- **QZ**: ...

---

## Answer Key

| Question | Answer |
|----------|--------|
| 1 | ... |
| 2 | ... |
| ... | ... |
| 13 | ... |

---

## Passage Metadata

| Property | Value |
|----------|-------|
| Total words | ~{word_count} |
| Paragraphs | {count} ({range}) |
| Estimated difficulty | Band {band} |
| Topic | {topic_category} |
| Question types | {type1} ({n1}), {type2} ({n2}), {type3} ({n3}) |
```

## Question type combination rules

Always use 2-3 types totalling 13 questions. Recommended combinations:

| Combo | Type 1 | Type 2 | Type 3 |
|-------|--------|--------|--------|
| A | Matching Headings (5) | T/F/NG (4) | Summary Completion (4) |
| B | Multiple Choice (4) | T/F/NG (5) | Sentence Completion (4) |
| C | Matching Headings (5) | Multiple Choice (4) | Summary Completion (4) |
| D | T/F/NG (5) | Matching Information (4) | Summary Completion (4) |
| E | Matching Headings (6) | T/F/NG (4) | Sentence Completion (3) |

## Answer explanation format

Every explanation MUST include:
1. Paragraph reference (e.g. "Paragraph C")
2. Exact quote from the passage in quotation marks
3. Reasoning connecting the quote to the answer

Example:
```
- **Q6 FALSE**: Paragraph B states "those who remained awake showed no such gain"
  -- they did not improve, but the passage does not say they performed worse.
  The statement claims they "performed worse," which is not supported.
```

## Passage generation constraints

- 800-1100 words for the passage body (excluding questions).
- 6-8 paragraphs labelled A through G/H.
- Each paragraph: 80-180 words.
- No bullet points or numbered lists within the passage.
- Topic sentence + supporting evidence + transition in each paragraph.
- At least one paragraph must present a counterargument or limitation.
- Final paragraph should offer a forward-looking synthesis.
