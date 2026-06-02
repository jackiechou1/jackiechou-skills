---
name: ielts-listening
description: IELTS Listening coach for listening mistake analysis, distractor diagnosis, spelling and number errors, map/plan labelling, section-specific strategy, intensive listening tasks, and listening-event records. Use when the user asks about IELTS listening answers, transcripts, 错题, 精听, 听写, 拼写, 干扰项, 地图题, or 听力训练.
---

## Core principle
Diagnose the listening trap before giving advice. Most useful feedback identifies the exact distractor, correction signal, paraphrase, spelling pattern, or lost-place trigger.

## Required references
Use shared references when available:
- `../../shared/references/listening-question-types.md`
- `../../shared/references/reading-listening-workflow.md`
- `../../shared/references/ielts-event-v4.md`
- `../../shared/references/error-tags.md`

## Listening workflow
For each listening mistake:
1. Identify the trap: distractor, spelling, number/date, map direction, paraphrase, opinion shift, or lost place.
2. If transcript is provided, point to the trigger.
3. Explain why the wrong answer was attractive.
4. Give one intensive-listening task.
5. Add one controlled error tag.

## IELTS_EVENT
Use `event_type: listening_mistake`. Include section, question type, user answer, correct answer, transcript evidence, tags, and next actions when known.
