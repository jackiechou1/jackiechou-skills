# Data contracts

Use these files as the minimum structured package.

## 1. project_brief.json
Required keys:
- `project_id`
- `title`
- `logline`
- `format`
- `target_duration_sec`
- `visual_style`
- `providers`

Recommended keys:
- `audience`
- `language`
- `genre`
- `theme`
- `tone`
- `characters`
- `beats`
- `default_location`

## 2. story_bible.json
Required keys:
- `project_id`
- `title`
- `logline`
- `theme`
- `world_rules`
- `scene_outline`

## 3. character_bible.json
Required keys:
- `project_id`
- `characters`

Each character should include:
- `character_id` or stable source id
- `name`
- `role`
- `appearance`
- `wardrobe`
- `voice`
- `motivation`
- `continuity_cues`

## 4. scene_list.json
Required keys:
- `project_id`
- `scenes`

Each scene should include:
- `scene_id`
- `scene_title`
- `location`
- `time_of_day`
- `dramatic_purpose`
- `summary`
- `beats`

## 5. shot_list.json
Required keys:
- `project_id`
- `shots`

Each shot should include:
- `scene_id`
- `shot_id`
- `shot_goal`
- `subject`
- `environment`
- `action`
- `camera`
- `lighting`
- `mood`
- `duration_sec`
- `continuity_refs`
- `image_prompt_seed`
- `video_prompt_seed`

## 6. image_tasks.json
Required keys:
- `project_id`
- `tasks`

Each image task should include:
- `task_id`
- `shot_id`
- `provider`
- `model`
- `fallback_providers`
- `prompt`
- `negative_prompt`
- `reference_keys`
- `expected_output`
- `status`

## 7. video_tasks.json
Required keys:
- `project_id`
- `tasks`

Each video task should include:
- `task_id`
- `shot_id`
- `provider`
- `model`
- `mode`
- `prompt`
- `duration_sec`
- `reference_keys`
- `expected_output`
- `status`

## 8. run_manifest.json
Required keys:
- `project_id`
- `title`
- `image_provider`
- `video_provider`
- `shot_count`
- `image_task_count`
- `video_task_count`

## 9. project_state.json
Required keys:
- `project_id`
- `current_stage`
- `stages`
- `gates`
- `execution`


## continuity_pack.json

Use this artifact to store stable style, character, and location anchors between screenwriting and task compilation. At minimum it should contain `style_anchor`, `character_anchors`, `location_anchors`, and `scene_reference_plan`.

## Additional execution-aware artifacts

### image_review.json and video_review.json
Store per-task review scores, review statuses, failure reasons, and rerun recommendations.

### timeline_manifest.json
Store editorial clip order, source media paths, durations, and timecodes.
