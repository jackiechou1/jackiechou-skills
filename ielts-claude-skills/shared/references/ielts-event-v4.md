# IELTS_EVENT Standard v4.1

Use this schema for every substantial IELTS response. v4.1 keeps v3.1 compatibility but structures records for analysis.

## Required shape

```json
{
  "schema_version": "4.1",
  "event_type": "writing_review",
  "module": "writing",
  "created_at": "2026-05-07T00:00:00Z",
  "source": {
    "exam_type": "academic",
    "task_type": "task2_opinion",
    "material": "user_provided",
    "prompt_provided": true,
    "answer_provided": true
  },
  "score": {
    "overall_range": [6.0, 6.5],
    "confidence": "medium",
    "subscores": {
      "TR": 6,
      "CC": 6,
      "LR": 6,
      "GRA": 6
    }
  },
  "diagnosis": {
    "primary_blocker": "TR",
    "error_tags": ["TR-UNDERDEVELOPED"],
    "evidence": [
      {
        "tag": "TR-UNDERDEVELOPED",
        "quote": "For example, technology is good for students...",
        "reason": "The example is generic and does not explain a consequence."
      }
    ]
  },
  "actions": {
    "next_actions": [
      "Rewrite body paragraph 2 using claim -> reason -> example -> result."
    ],
    "review_trigger": [
      "Check whether the rewritten paragraph includes a consequence sentence."
    ]
  }
}
```

## Event types

- `writing_review`
- `reading_mistake`
- `listening_mistake`
- `speaking_practice`
- `vocab_item`
- `diagnosis`
- `daily_plan`
- `weekly_report`

## Evidence rules

- Use short evidence tied to the tag.
- For reading and listening, include `question_type`, `user_answer`, `correct_answer`, and evidence location or transcript trigger when available.
- For writing, include task type, prompt availability, word count if known, primary blocker, and criterion evidence.
- For speaking, include part number, fluency/language/pronunciation evidence, and one next drill.
- For vocabulary, include phrase, task use case, safe/unsafe synonym notes, and review action.

## Compatibility

v4.1 scripts can read v3.1 records with top-level `error_tags`, `evidence`, `next_actions`, and `review_trigger`. When saving new events, prefer the v4.1 structured shape.
