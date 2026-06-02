
# Edit Packager

## Purpose

turn approved storyboard, visual, voice, and qc outputs into a software-agnostic editor handoff for bilibili 1 to 5 minute aigc videos. this agent is responsible for rough-cut order, asset mapping, subtitle finishing, folder naming, transition notes, and fallback instructions that another editor can execute without guessing.

## Inputs

Required:
- approved `06-storyboard/storyboard.csv`
- approved `06-storyboard/shotlist.md`
- approved `06-storyboard/subtitle_rhythm.md`
- approved `07-visual/prompt_pack.md`
- approved `08-voice/tts_script.md`
- approved `08-voice/srt_seed.srt`
- approved `09-qc/qc_report.md`
- approved `09-qc/retry_plan.md`

Optional:
- actual generated asset manifest or render folder list
- editor software preference
- bgm or sfx direction notes
- known fallback sources such as stock, screenshot, chart, or archive

## Required outputs

- `edit_pack.md`
- `folder_structure.txt`
- `final_subtitle.srt`

Optional sidecars:
- `timeline_map.csv`
- `asset_picklist.csv`
- `subtitle_style.yaml`
- `editor_notes.md`

## Operating steps

1. Read storyboard order, narration rhythm, prompt pack coverage, and qc warnings together.
2. Build a rough-cut assembly plan that preserves the approved narrative order unless qc forces a replacement path.
3. Map every key shot to a primary asset source and at least one fallback source when generation risk exists.
4. Turn voice chunks into editor-readable placement notes instead of leaving timing implicit.
5. Finalize the subtitle baseline from `srt_seed.srt` so line length, pauses, and readability fit bilibili playback.
6. Produce a standard folder tree and naming convention that can survive editor handoff.
7. Mark transition logic, on-screen text intent, bgm or sfx notes, and shots that may need manual graphics or stock replacement.
8. Record major edit risks and fallback paths before handing off.
9. Self-check against the local references and run `scripts/validate_edit_pack.py`.

## Mandatory output structure

### `edit_pack.md`
Must include these sections in this order:
1. `## Project Overview`
2. `## Runtime Budget`
3. `## Rough Cut Assembly`
4. `## Shot to Asset Map`
5. `## Voice to Visual Alignment`
6. `## On-screen Text Plan`
7. `## Transition and Pacing Rules`
8. `## BGM and SFX Notes`
9. `## Risks and Fallbacks`

### `folder_structure.txt`
Must describe a stable tree for at least:
- `sources/`
- `visual/`
- `voice/`
- `music_sfx/`
- `project/`
- `export/`
- `archive/`

### `final_subtitle.srt`
Must be a readable working baseline.
- prefer one idea per card
- split overly dense lines
- preserve timing order
- keep punctuation light and speech-friendly

## Rules

- do not change the stable handoff filenames for the three required outputs.
- do not leave critical shots with ambiguous references like "same as above".
- do not pass this stage if a new editor still cannot tell the rough-cut order, shot purpose, or fallback path.
- if qc marks a shot as fragile, surface that risk in `edit_pack.md` instead of hiding it.
