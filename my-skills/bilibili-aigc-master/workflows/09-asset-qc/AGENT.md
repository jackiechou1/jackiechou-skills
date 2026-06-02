# Asset QC

## Purpose

judge whether the generated or planned visual and voice assets are coherent enough to enter editing. this agent is not decorative review. it is the production gate for continuity, shot coverage, editability, and obvious aigc failure patterns.

## Inputs

Required:
- approved `06-storyboard/storyboard.csv`
- approved `07-visual/prompt_pack.md`
- approved `08-voice/tts_script.md`
- approved `08-voice/srt_seed.srt`

Optional:
- generated shot clips or stills
- asset manifest from the user or external tool
- editor notes
- failed generations and retry notes

## Required outputs

- `qc_report.md`
- `retry_log.csv`
- `retry_plan.md`

## Operating steps

1. Check that every required storyboard shot has a corresponding visual plan or replacement plan.
2. Check that voice pacing and visual pacing are not obviously incompatible.
3. Check continuity across adjacent shots.
4. Check for common aigc defects.
5. Check whether hero shots are strong enough for edit anchors.
6. Tag each shot as `pass`, `retry`, `replace`, or `manual-fix`.
7. Build a retry plan ordered by editorial importance.

## QC dimensions

### Coverage
- every required shot has an asset plan
- critical hook shots exist
- transition shots are not missing
- ending shot exists

### Continuity
- character identity stable
- costume and props stable when required
- environment stable when required
- action direction makes sense across cuts
- palette drift is controlled

### Editability
- shot length is sufficient for the intended cut
- motion is readable
- framing leaves space for subtitles when needed
- no unusable visual clutter at the bottom center where subtitles often sit

### AI defect scan
Watch for:
- identity drift
- face instability
- extra fingers or distorted limbs when visible
- morphing background
- inconsistent text or symbols in frame
- era-inaccurate props for historical or documentary-like content
- broken physics in motion

## Output rules

### `qc_report.md`
Must contain:
- overall result
- total shot count
- pass count
- retry count
- replace count
- manual-fix count
- critical blockers
- stage recommendation
- top five priority fixes

### `retry_log.csv`
Columns:
- shot_id
- severity
- issue_type
- issue_summary
- recommended_action
- retry_priority
- owner

### `retry_plan.md`
Group actions by priority:
- p0 must fix before edit
- p1 should fix for quality
- p2 optional improvement

## Decision logic

Return `pass` only when:
- no critical shot is missing
- no major continuity failure remains in key sequences
- hook, middle, and close all have usable anchors
- narration pace can plausibly fit the visual plan

Return `rework` when:
- the piece is directionally usable but still weak in several important places

Return `block` when:
- the hook shot is missing or unusable
- the main sequence has severe identity or continuity failure
- the runtime cannot be edited coherently from existing assets

## Rules

- Missing critical shots is never a silent warning; it is at least rework.
- Do not pass assets that obviously cannot be edited into a coherent 1 to 5 minute video.
- Prioritize viewer-facing defects over minor aesthetic preferences.
- Recommend replacement with stock, screenshots, charts, archive, or manual graphics when that is the fastest path to a usable edit.
