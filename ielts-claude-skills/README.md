# IELTS Skills v4.1 Coach System

This release upgrades the v3.1 minimal closed loop into a target-driven IELTS coach system.

## What changed in v4.1

- Added learner profile: `~/.ielts/profile.json`.
- Added config and version tracking: `~/.ielts/config.json`, root `VERSION`, and `CHANGELOG.md`.
- Upgraded events to `IELTS_EVENT v4.1` with structured `source`, `score`, `diagnosis`, and `actions`.
- Kept v3.1 event compatibility: old events can be saved, read, reported, and migrated.
- Added structured tag data in `shared/data/error_tags.json`.
- Added schemas, fixtures, tests, migration tools, export tools, validation tools, and unified CLI.
- Added expanded reference libraries for writing, reading, listening, speaking, vocabulary, scoring confidence, and privacy.

## Included skills

- `ielts`: main router and daily coach
- `ielts-diagnosis`: target-gap diagnosis, daily plan, weekly report
- `ielts-writing`: writing scoring, correction, and rewrite loop
- `ielts-reading`: reading mistake analysis and question-type strategy
- `ielts-listening`: listening mistake analysis and intensive listening tasks
- `ielts-speaking`: speaking feedback and flexible answer practice
- `ielts-vocab`: task-based vocabulary and synonym bank
- `ielts-reading-gen`: reading passage and question generator (MD/PDF/LaTeX/Word)
- `ielts-writing-gen`: writing prompt, model answer, and scoring commentary generator (MD/PDF/LaTeX/Word)
- `ielts-translation`: Chinese-English bilingual translation practice generator (MD/PDF/LaTeX/Word)
- `ielts-speaking-practice`: shadowing/read-aloud/retelling with TED/speeches/NCE4/FT/Economist + TTS audio
- `ielts-listening-gen`: listening exercises with transcripts, distractors, annotations + multi-voice TTS audio

## Local data

Claude Code version stores data in:

```text
~/.ielts/
```

Initialize:

```bash
python shared/scripts/ielts.py init
```

Manage profile:

```bash
python shared/scripts/ielts.py profile show
python shared/scripts/ielts.py profile update --target-writing 7.0 --current-writing 6.0 --exam-date 2026-08-15
```

Save an event:

```bash
python shared/scripts/save_event.py --event-json '{"schema_version":"4.1","event_type":"writing_review","module":"writing","source":{"exam_type":"academic","task_type":"task2_opinion","material":"user_provided","prompt_provided":true,"answer_provided":true},"score":{"overall_range":[6.0,6.5],"confidence":"medium","subscores":{"TR":6,"CC":6,"LR":6,"GRA":6}},"diagnosis":{"primary_blocker":"TR","error_tags":["TR-UNDERDEVELOPED"],"evidence":[{"tag":"TR-UNDERDEVELOPED","quote":"technology is good","reason":"The example is generic."}]},"actions":{"next_actions":["Rewrite one body paragraph using claim -> reason -> example -> result."],"review_trigger":["Check whether the paragraph includes a consequence sentence."]}}'
```

Plan and report:

```bash
python shared/scripts/ielts.py plan today --minutes 90
python shared/scripts/ielts.py plan week --hours 10
python shared/scripts/ielts.py report dashboard
python shared/scripts/ielts.py report weekly
```

Validate and export:

```bash
python shared/scripts/ielts.py validate
python shared/scripts/ielts.py export --format markdown --output ~/.ielts/export.md
```

Migrate v3.1 events:

```bash
python shared/migrations/migrate_v3_1_to_v4.py --dry-run
python shared/migrations/migrate_v3_1_to_v4.py --apply
```

## ChatGPT-compatible behavior

If local file writes are unavailable, each skill should still output a copyable `IELTS_EVENT v4.1` block. The user can paste multiple event blocks later to generate plans or reports.

## Not included by design

- React dashboard
- Claude status bar
- complex database
- full SRS algorithm
- copyrighted IELTS test content

These remain later candidates after the v4.1 data and reporting layer is stable.
