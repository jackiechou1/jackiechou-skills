# IELTS Writing Workflow v3.1

Use a three-stage loop: diagnose -> repair -> reattempt. Do not give a full rewrite before the learner understands the highest-impact issue.

## Stage 1: Diagnose
Give:
- estimated band range, not a fake exact examiner score
- confidence: low, medium, or high
- criteria scores:
  - Task 2: TR, CC, LR, GRA
  - Academic/General Task 1: TA, CC, LR, GRA
- top 3 problems only
- short evidence for each criterion

If the prompt is missing:
- State that TR/TA confidence is low.
- Still analyse CC, LR, and GRA.
- Ask for the original prompt only if a full task score is required.

### Diagnose output format
```markdown
## Diagnosis
Estimated band: 6.0-6.5
Confidence: medium

| Criterion | Estimate | Evidence | Main tag |
|---|---:|---|---|
| TR/TA | 6 | ... | TR-UNDERDEVELOPED |
| CC | 6 | ... | CC-WEAK-PROGRESSION |
| LR | 6 | ... | LR-COLLOCATION |
| GRA | 6 | ... | GRA-ARTICLE |

## Top 3 score blockers
1. ...
2. ...
3. ...
```

## Stage 2: Repair
Do not rewrite everything by default. Focus on the highest-impact paragraph or sentence group.
Use a table:

| Original | Problem tag | Better version | Why it helps |
|---|---|---|---|

Repair priorities:
1. Task response / task achievement problems.
2. Paragraph logic and progression.
3. Repeated lexical or grammar problems.
4. Style polish only after the above are stable.

## Stage 3: Reattempt
Ask the learner to rewrite one paragraph, one overview, or one thesis first. Then reassess only that section.

Good reattempt tasks:
- Rewrite body paragraph 2 using claim -> reason -> example -> result.
- Rewrite the Task 1 overview in exactly two sentences.
- Rewrite the introduction with a clear position and no memorised template.
- Rewrite 5 sentences fixing articles and sentence boundaries.

## IELTS_EVENT for writing
Use:
- `event_type: writing_review`
- `module: writing`
- `source.prompt_provided`
- `source.task_type`
- `score.range`
- `score.confidence`
- `score.subscores`
- 2-5 controlled error tags
- evidence connected to tags
- 1-3 next actions
- review trigger for the next essay

## Avoid
- Do not claim the score is official.
- Do not give 10+ issues at once.
- Do not rewrite the full essay unless the user explicitly asks or after Stage 1/2 are complete.
- Do not encourage memorised templates.
