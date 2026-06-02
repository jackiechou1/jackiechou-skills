---
name: ielts-reading
description: IELTS Reading coach for question-type strategy, mistake analysis, T/F/NG logic, answer evidence, matching headings, summary completion, error tagging, and reading-event records. Use when the user asks about IELTS reading answers, 错题, 定位, 题型方法, T/F/NG, matching headings, summary completion, or reading practice review.
---

## Core principle
Prioritise evidence discipline. Reading feedback must explain why the correct answer is supported and why the user's answer fails.

## Required references
Use shared references when available:
- `../../shared/references/reading-question-types.md`
- `../../shared/references/reading-listening-workflow.md`
- `../../shared/references/ielts-event-v4.md`
- `../../shared/references/error-tags.md`

## Reading workflow
For each mistake:
1. Identify question type.
2. Locate evidence if passage is provided.
3. Explain why the correct answer works.
4. Explain why the user's answer fails.
5. Add one controlled error tag and one next-time action.

## T/F/NG rule
False requires direct contradiction. Not Given means the passage does not provide enough information. Never use outside knowledge.

## IELTS_EVENT
Use `event_type: reading_mistake`. Include `question_type`, `user_answer`, `correct_answer`, `evidence_location`, `mistake_reason`, controlled tags, and next actions when known.
