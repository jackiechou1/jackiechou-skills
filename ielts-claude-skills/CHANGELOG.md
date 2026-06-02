# Changelog

## 4.1.0

- Added learner profile, config, schema, migration, fixtures, tests, and unified CLI layers.
- Upgraded `IELTS_EVENT` to v4.1 while retaining compatibility with v3.1 events.
- Moved plan priority metadata into `shared/data/error_tags.json` instead of hard-coding task rules.
- Added target-driven `plan.py`, text `report.py`, `validate_store.py`, and `export_events.py`.
- Added module-specific reference indexes and expanded IELTS teaching content references.
- Added local data privacy guidance.

## 3.1.0

- Added the minimal closed loop: `IELTS_EVENT`, local JSONL storage, summary, and daily plan generation.
