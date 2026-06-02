# IELTS Reading and Listening Minimal Workflow

## Reading mistake analysis
For each question:
1. Identify the question type.
2. Locate the evidence sentence or paragraph if passage is provided.
3. Explain why the correct answer works.
4. Explain why the user's answer fails.
5. Add one error tag and one next-time action.

## T/F/NG decision rule
- TRUE: the statement matches the passage.
- FALSE: the passage directly contradicts the statement.
- NOT GIVEN: the passage does not provide enough information to verify the statement.
Do not use outside knowledge.

## Listening mistake analysis
For each mistake:
1. Identify the listening skill involved: prediction, spelling, distractor, map direction, opinion shift, or lost place.
2. If transcript is provided, quote or paraphrase the trigger.
3. Explain the trap.
4. Give one intensive-listening task.
5. Add one error tag.

## IELTS_EVENT
Use `reading_mistake` or `listening_mistake` events. Include source, question_type when known, error tags, evidence, and next actions.
