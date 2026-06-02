# State Machine

## Primary states
- `init`
- `intake_done`
- `strategy_done`
- `topic_done`
- `evidence_done`
- `script_done`
- `storyboard_done`
- `visual_done`
- `voice_done`
- `qc_done`
- `edit_done`
- `title_cover_done`
- `release_done`
- `review_done`

## Stage result values
- `pass`
- `rework`
- `block`

## Transition rules
- `pass`: move to next stage.
- `rework`: stay on current stage, increment version, create rework note.
- `block`: halt workflow and wait for user action.

## Mandatory metadata in project_state.yaml
- `project_id`
- `project_name`
- `current_stage`
- `primary_goal`
- `video_duration_seconds`
- `content_type`
- `status`
- `latest_passed_stage`
- `versions`
- `gates`
- `updated_at`

## Rollback rules
Rollback is allowed only to the immediate previous content-building stage unless the issue is systemic. Systemic issues include bad topic choice, missing evidence, legal risk, or invalid duration scope.
