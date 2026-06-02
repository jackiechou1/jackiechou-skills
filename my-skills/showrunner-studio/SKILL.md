---
name: showrunner-studio
description: orchestrate a screenplay-to-storyboard-to-image-to-video workflow for ai filmmaking, plus async provider sync, browser worker export, post-execution review, and timeline assembly. use when chatgpt needs to turn a story idea, treatment, or rough script into a screenplay package, continuity pack, shot list, provider-routed image generation tasks, seedance or jimeng video director prompts, a resumable project state, browser job specs for external workers, result manifests from external systems, async remote job polling, review artifacts for retry or manual qa, or an editorial timeline manifest. especially useful for sop design, continuity control, approval gates, model routing across seedance, jimeng, z-image, and midjourney, and for separating planning from execution workers, browser automation, remote provider sync, result-ingest runtimes, and downstream editorial handoff.
---

# Showrunner Studio

Use this skill as the single control plane for a multi-step ai filmmaking workflow. Treat screenwriting, storyboard planning, image generation, video generation, continuity logic, review logic, browser workers, async provider sync, and rerun logic as one explicit pipeline with structured intermediate artifacts.

## Core operating model
Always convert creative requests into structured artifacts before calling image or video systems.

1. Normalize the user's idea into `project_brief.json`.
2. Generate the screenwriting package using the rules in [references/screenwriting-guidelines.md](references/screenwriting-guidelines.md).
3. Generate `continuity_pack.json` to preserve stable character, location, wardrobe, prop, and style anchors. See [references/continuity-strategy.md](references/continuity-strategy.md).
4. Convert scenes into a machine-readable `shot_list.json` using [references/workflow.md](references/workflow.md).
5. Compile storyboard image tasks using [references/prompt-compiler-guidelines.md](references/prompt-compiler-guidelines.md).
6. Compile per-shot video tasks from the shot list and storyboard assets.
7. Assemble `run_manifest.json` with `scripts/build_run_manifest.py`.
8. Manage status, approvals, reruns, queue claims, browser job specs, worker results, async sync, partial rebuilds, review artifacts, and editorial handoff using [references/operating-model.md](references/operating-model.md), [references/worker-runtime.md](references/worker-runtime.md), [references/browser-worker-bridge.md](references/browser-worker-bridge.md), [references/async-sync.md](references/async-sync.md), [references/quality-review.md](references/quality-review.md), and [references/timeline-assembly.md](references/timeline-assembly.md).

Never jump directly from a raw screenplay to provider calls. Always create the intermediate packages in [references/data-contracts.md](references/data-contracts.md).

## Workflow router
Choose the lightest valid workflow for the user's request.

- **new story idea, campaign brief, or concept**: run the full pipeline.
- **existing script that needs production planning**: skip drafting the screenplay and start from scene extraction.
- **existing shot list that needs execution packaging**: compile image tasks, video tasks, and the run manifest only.
- **failed shots, style drift, continuity issues, or broken worker outputs**: rebuild only the affected layer and its downstream artifacts, then generate review artifacts before rerunning.
- **provider integration or runtime wiring**: use runtime-mode guidance in [references/runtime-modes.md](references/runtime-modes.md) and [references/provider-profiles.md](references/provider-profiles.md).
- **external worker or browser automation integration**: use [references/browser-worker-bridge.md](references/browser-worker-bridge.md) and [references/worker-runtime.md](references/worker-runtime.md).
- **async job polling or webhook-like ingest**: use [references/async-sync.md](references/async-sync.md).
- **post-generation qa or editorial handoff**: use [references/quality-review.md](references/quality-review.md) and [references/timeline-assembly.md](references/timeline-assembly.md).

## Required outputs
For a full project, produce these outputs in order:

- `project_brief.json`
- `story_bible.json`
- `character_bible.json`
- `continuity_pack.json`
- `scene_list.json`
- `shot_list.json`
- `image_tasks.json`
- `video_tasks.json`
- `run_manifest.json`
- `project_state.json`

For execution-aware projects, also emit these when relevant:

- `image_review.json`
- `video_review.json`
- `timeline_manifest.json`
- `*.browser-job.json`
- `*.succeeded.json` or `*.failed.json` result manifests

Use the field definitions in [references/data-contracts.md](references/data-contracts.md). When the user already supplied partial artifacts, preserve stable ids and only regenerate missing or downstream layers.

## Provider routing defaults
Apply these defaults unless the user overrides them:

- **image.default_provider**: `seedance-image`
- **image.fallback_providers**: `z-image`, `midjourney`
- **video.default_provider**: `seedance-video`
- **video.mode priority**: `i2v` when a storyboard reference exists, otherwise `t2v`

Treat `seedance` as a routing label, not a hardcoded single model. Keep the provider label stable and update the adapter implementation rather than rewriting the workflow.

## Continuity and review rules
Maintain cross-shot continuity explicitly.

- reuse stable `character_id`, `scene_id`, and `shot_id` values
- keep a separate continuity artifact for palette, wardrobe, props, mood, and location anchors
- use the same reference assets for reruns unless the user requested a style reset
- pause at human approval gates after screenplay, storyboard, image task compilation, and video task compilation unless the user explicitly wants a full automatic pass
- prefer `shot_list + storyboard image + continuity refs` over raw screenplay text for video prompting
- score worker outputs before reruns; distinguish `retryable` technical failures from `manual_review` creative failures
- build timeline manifests only from completed or review-approved video outputs

## Queue, browser, and sync rules
Use file-based queue contracts when execution is handled outside the planning runtime.

- emit queue items into a pending folder
- allow workers to claim tasks explicitly
- export browser worker specs from claimed tasks rather than raw pending tasks when duplicate submission matters
- accept worker result manifests before updating project state
- separate async provider submission from completion and use remote job polling for long-running tasks
- mark retryable failures without rebuilding the whole package
- rerun only affected tasks and downstream dependencies
- keep review and editorial assembly separate from raw task execution so the same assets can be reused in different cuts

## Scripts
Use these bundled scripts when appropriate:

- `scripts/create_repo_scaffold.py`: create a quick starter repository skeleton for this workflow
- `scripts/validate_project_package.py`: validate a package of json artifacts and report missing or malformed files
- `scripts/build_run_manifest.py`: combine shot, image, and video tasks into one manifest
- `scripts/emit_result_manifest.py`: emit a worker result manifest for a completed or failed task
- `scripts/review_tasks.py`: build heuristic image and video review artifacts from generated outputs
- `scripts/build_timeline_manifest.py`: build an editorial timeline manifest from finished video tasks
- `scripts/run_worker_loop.py`: simulate a queue worker that claims tasks, emits results, and archives claims
- `scripts/prepare_browser_job.py`: export a claimed queue item into a browser worker job spec
- `scripts/record_external_result.py`: write an externally completed or failed result into the manifest flow
- `scripts/sync_remote_jobs.py`: poll async provider jobs and summarize which tasks completed, failed, or are still running

## References
Load these files based on the step you are executing:

- [references/source-extraction-map.md](references/source-extraction-map.md) for what to port from each upstream project
- [references/operating-model.md](references/operating-model.md) for architecture, stage gates, runtime boundaries, review, and editorial handoff
- [references/workflow.md](references/workflow.md) for the end-to-end sop
- [references/data-contracts.md](references/data-contracts.md) for required structured outputs
- [references/continuity-strategy.md](references/continuity-strategy.md) for continuity pack design and rerun boundaries
- [references/screenwriting-guidelines.md](references/screenwriting-guidelines.md) for the script generation rules derived from shanyin
- [references/prompt-compiler-guidelines.md](references/prompt-compiler-guidelines.md) for storyboard and video prompt compilation
- [references/runtime-modes.md](references/runtime-modes.md) for mock, browser, and http runtime behavior
- [references/provider-profiles.md](references/provider-profiles.md) for runtime config and provider response path design
- [references/browser-worker-bridge.md](references/browser-worker-bridge.md) for claimed-task export and browser worker contracts
- [references/async-sync.md](references/async-sync.md) for remote job polling and ingest rules
- [references/worker-runtime.md](references/worker-runtime.md) for claim, complete, fail, ingest, retry, and worker-loop behavior
- [references/quality-review.md](references/quality-review.md) for image/video qa, scoring, retry, and manual review routing
- [references/timeline-assembly.md](references/timeline-assembly.md) for editorial clip ordering and timeline handoff
