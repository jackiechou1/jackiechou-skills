# Scoring Confidence Rules v4.1

Use confidence to avoid fake precision.

## High confidence

Use `high` only when:

- original task prompt or question is provided
- full learner answer is provided
- enough context exists to judge task achievement or answer evidence
- the task type is clear

## Medium confidence

Use `medium` when:

- answer is complete but one context element is missing
- prompt is paraphrased but still clear
- reading/listening evidence is partial
- speaking answer is written transcript, not audio

## Low confidence

Use `low` when:

- prompt, passage, audio, or transcript is missing
- the answer is fragmentary
- a score would depend heavily on unavailable context
- pronunciation or fluency is inferred from text only

## Score output

- Writing: prefer band range, e.g. `[6.0, 6.5]`.
- Speaking from text only: avoid precise pronunciation scoring.
- Reading/listening mistake analysis: score only when enough answers are supplied.
- Plans and reports: report score signals from saved events instead of inventing current scores.
