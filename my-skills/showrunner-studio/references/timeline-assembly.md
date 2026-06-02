# Timeline Assembly

Use this layer after video execution and optional review.

## Purpose

Create an editorial handoff package without forcing the planner to become a video editor.

## Inputs

- `shot_list.json`
- `video_tasks.json`
- optional `image_tasks.json`
- optional review artifacts

## Output

Write `timeline_manifest.json` with:

- `clip_id`
- `scene_id`
- `shot_id`
- `video_path`
- `image_path`
- `duration_sec`
- `timeline_order`
- `timecode_in_sec`
- `timecode_out_sec`
- `review_status`
- `status`

## Rules

- preserve scene order first, then shot order inside each scene
- exclude failed or not-ready video tasks
- optionally require review pass before inclusion
- keep timeline assembly deterministic so the same inputs always produce the same order
