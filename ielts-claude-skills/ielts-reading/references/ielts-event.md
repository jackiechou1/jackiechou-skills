# IELTS_EVENT Standard v3.1

Use this event block as the single cross-platform record format for the IELTS learning loop.

## Design goal
Keep one event shape that works in both environments:
- Claude Code: save the event to `~/.ielts/events.jsonl` with `shared/scripts/save_event.py`.
- ChatGPT: output the same valid JSON block for the user to copy, export, or paste back later.

## Required fields
Every substantial IELTS response must produce an `IELTS_EVENT` with:
- `event_type`: one of `writing_review`, `reading_mistake`, `listening_mistake`, `speaking_practice`, `vocab_item`, `diagnosis`, `daily_plan`, `weekly_report`.
- `module`: one of `writing`, `reading`, `listening`, `speaking`, `vocab`, `diagnosis`, `router`.
- `error_tags`: controlled tags from `references/error-tags.md`.
- `next_actions`: concrete training actions, not vague advice.

## Recommended v3.1 schema
```json
{
  "event_type": "writing_review",
  "module": "writing",
  "created_at": "ISO-8601 timestamp if available, otherwise omit and let the save script fill it",
  "source": {
    "exam_type": "academic | general | unknown",
    "task_type": "task1 | task2 | passage | section | part1 | part2 | part3 | vocab | unknown",
    "material": "optional source, e.g. Cambridge IELTS 18 Test 2",
    "prompt_provided": true,
    "user_answer_provided": true
  },
  "score": {
    "overall": 6.5,
    "range": [6.0, 6.5],
    "confidence": "low | medium | high",
    "subscores": {
      "TR_or_TA": 6,
      "CC": 7,
      "LR": 6,
      "GRA": 6
    }
  },
  "error_tags": ["TR-UNDERDEVELOPED", "LR-COLLOCATION"],
  "evidence": [
    "Main ideas are relevant but explanation is thin.",
    "Several word combinations are understandable but unnatural."
  ],
  "next_actions": [
    "Rewrite body paragraph 2 using claim -> reason -> example -> result.",
    "Create 5 topic-specific collocation sentences from the corrected version."
  ],
  "review_trigger": [
    "Check whether TR-UNDERDEVELOPED appears again in the next essay."
  ],
  "notes": "optional short note"
}
```

## Scoring confidence rules
Use confidence to avoid fake precision.
- `high`: original prompt/material and full user answer are provided; the task is clear.
- `medium`: enough content is provided, but one element is missing or the answer is partial.
- `low`: original prompt, passage, audio transcript, or important context is missing.

For writing, prefer a band range over a fake exact score. Example: `"range": [6.0, 6.5]`.

## Evidence rule
Each important score or tag should have short evidence. Avoid empty tags without explanation.
Good evidence: `"The second body paragraph gives an opinion but does not explain the consequence."`
Weak evidence: `"Needs improvement."`

## Next action rule
Each event should produce 1-3 actions that are concrete enough to do today.
Good action: `"Rewrite the overview in 2 sentences using highest/lowest + overall trend."`
Weak action: `"Improve writing."`

## Output rule
At the end of substantial feedback, include:

```markdown
## IELTS_EVENT
```json
{ ...valid JSON... }
```
```

## Claude Code local save rule
When working in Claude Code and the user wants records saved, run:

```bash
python shared/scripts/init_store.py
python shared/scripts/save_event.py --event-json '<PASTE_VALID_JSON>'
```

If paths differ, use the scripts bundled with the installed suite. Never claim saving succeeded unless the script confirms it.
