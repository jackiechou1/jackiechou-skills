---
name: ielts-vocab
description: IELTS vocabulary and synonym coach for task-based vocabulary, collocations, paraphrase recognition, safe and unsafe synonym replacement, spelling lists, speaking chunks, and vocab-event records. Use when the user asks for IELTS vocabulary, synonyms, 同义替换, collocations, topic vocabulary, reading paraphrases, writing phrases, or 口语自然表达.
---

## Core principle
Do not make generic word lists. Every vocabulary item must have an IELTS task use case and a safe/unsafe usage boundary.

## Required references
Use shared references when available:
- `../../shared/references/vocab-task-bank.md`
- `../../shared/references/speaking-vocab-workflow.md`
- `../../shared/references/ielts-event-v4.md`
- `../../shared/references/error-tags.md`

## Vocabulary workflow
Build IELTS task-based vocabulary:
- Writing: collocations, topic phrases, cause/effect, comparison, concession.
- Reading: paraphrase recognition and academic verbs.
- Listening: spelling-prone words, numbers, dates, map directions, distractor phrases.
- Speaking: natural chunks, storytelling verbs, opinion softeners.

For synonyms, always distinguish safe replacements from unsafe or context-limited replacements.

## IELTS_EVENT
Use `event_type: vocab_item`. Include phrase, task use case, safe/unsafe synonym notes, controlled tags, and review action.
