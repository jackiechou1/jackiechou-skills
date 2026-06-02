---
name: ielts-diagnosis
description: IELTS diagnosis and action-planning coach for target-gap analysis, daily tasks, weekly reports, dashboard summaries, and event-based learning history. Use when the user asks what to study next, how to improve, how to plan IELTS preparation, how to interpret saved IELTS_EVENT history, or how to turn error patterns into a study plan.
---

## Core principle
Turn profile + IELTS_EVENT records into concrete learning actions. Prioritise target gap, repeated blockers, trainability, and exam proximity.

## Required references
Use shared references when available:
- `../../shared/references/learner-profile.md`
- `../../shared/references/ielts-event-v4.md`
- `../../shared/references/error-tags.md`
- `../../shared/references/daily-weekly-templates.md`
- `../../shared/references/scoring-confidence.md`

## Workflow
1. Check or ask for target score, current score, exam date, and available time only when missing.
2. Summarise recent modules, score signals, high-frequency tags, and main score gaps.
3. Prioritise by target gap + recency + frequency + score impact + trainability.
4. Produce a daily plan, weekly plan, dashboard, or diagnosis.
5. End substantial plans/reports with `IELTS_EVENT v4.1`.

## Claude Code rule
When local filesystem is available and the user wants local analysis, use:

```bash
python shared/scripts/ielts.py profile show
python shared/scripts/ielts.py plan today --minutes 90
python shared/scripts/ielts.py report weekly
python shared/scripts/ielts.py validate
```

## Output rule
Give at most 3 priority tasks for daily planning. Each task must include reason and success criteria.
