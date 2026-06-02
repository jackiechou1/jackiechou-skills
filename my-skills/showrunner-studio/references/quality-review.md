# Quality Review

Use this layer after image/video execution and before editorial assembly.

## Purpose

- separate technical failures from creative failures
- keep reruns scoped to the smallest affected unit
- preserve continuity anchors during retries
- prevent half-failed shots from leaking into editorial packages

## Review statuses

- `pass`: output is safe to keep
- `retryable`: rerun with the same continuity anchors and refined director notes
- `manual_review`: output exists but the failure mode is creative or ambiguous
- `not_ready`: task has not finished execution yet

## Minimum checks

For each image or video task, evaluate:

1. output file exists
2. metadata or worker sidecar exists
3. dependencies are already complete
4. prompt is non-trivial and still aligned with the shot intent
5. continuity bundle or reference keys exist
6. provider trace, worker result, or callback trace exists
7. for video tasks, the source storyboard image still exists and is approved or completed

## Retry policy

When a task is retryable:

- keep `scene_id`, `shot_id`, and continuity refs stable
- do not rewrite the whole screenplay
- adjust only the director notes, prompt emphasis, or provider route
- preserve reference assets unless the user explicitly wants a style reset

## Outputs

Write:

- `image_review.json`
- `video_review.json`

Each item should include `task_id`, `review_score`, `review_status`, `reasons`, and `recommendations`.
