# Learner Profile v4.1

The learner profile makes planning target-driven rather than only error-driven.

Default local path:

```text
~/.ielts/profile.json
```

Recommended fields:

```json
{
  "schema_version": "4.1",
  "exam_type": "academic",
  "target": {
    "overall": 7.0,
    "listening": 7.0,
    "reading": 7.0,
    "writing": 6.5,
    "speaking": 6.5
  },
  "current": {
    "listening": 6.5,
    "reading": 6.5,
    "writing": 6.0,
    "speaking": 6.0
  },
  "exam_date": null,
  "weekly_hours": 10,
  "language": "zh"
}
```

Planning priority should combine:

- target-current score gap
- recent error frequency
- error tag score impact
- trainability
- exam date proximity
- recent practice volume by module

Do not ask for all fields every time. Ask only for missing information that changes the plan.
