---
name: xhs-comment-crawl
description: xiaohongshu explore-browser research and comment demand-mining workflow. use when chatgpt needs to open xiaohongshu explore in a browser, wait for qr login, persist session json, discover candidate notes from topic or direct note urls, crawl comments through mcp first with playwright fallback, filter demand pain complaint signals, export csv/json artifacts, cluster signals across notes, resume from checkpoints, enforce privacy-safe outputs, evaluate run quality, and render a full embedded user-insight report bundle from mined comments.
---

# XHS Comment Crawl

Use this skill as the **single entrypoint** for Xiaohongshu comment mining.

## Workflow

### 1. Check readiness first

Run:

```bash
python3 -m scripts.runtime.status --json
```

Read these fields before choosing a route:

- `login_route_available`
- `browser_discovery_route_available`
- `playwright_comment_crawl_route_available`
- `suggested_route`
- `blockers`
- `next_actions`

If `playwright_installed` is false, run:

```bash
python3 -m scripts.runtime.setup --only-python --json
```

If the environment has no Playwright browser cache, prefer **system Chrome / Edge + CDP**. Do not block on bundled browser download when a local browser exists.

### 2. Prepare login state

Default route: **cdp**.

```bash
python3 -m scripts.runtime.login --mode cdp --cdp-url http://127.0.0.1:9222
```

This route should:

1. launch or attach to a local Chrome / Edge debug browser
2. open `https://www.xiaohongshu.com/explore`
3. wait for user QR login
4. persist:
   - `cookies.json`
   - `xhs_storage_state.json`
   - `session_meta.json`

If the user already has cookies or storage state, import them instead:

```bash
python3 -m scripts.runtime.login --mode import --cookies-file <cookies.json>
python3 -m scripts.runtime.login --mode import --storage-state-file <storage.json>
```

### 3. Load and persist effective config

Inspect merged config and optionally feed a custom JSON override:

```bash
python3 -m scripts.runtime.config_center --json
python3 -m scripts.runtime.config_center --config ./my-config.json --out ./runs/effective_config.json
```

Use config files instead of hard-coding thresholds, keyword dictionaries, cluster settings, resume flags, or privacy options.

### 4. Choose the entry path

Use one of these paths:

- **topic path**: the user gives a topic or seed keywords -> open explore, optionally trigger on-page search, discover candidate notes, deep inspect selected notes, crawl comments, mine signals, cluster them, sanitize outputs, evaluate the run, and write reports
- **note-url path**: the user gives one or more Xiaohongshu note URLs -> skip discovery, crawl comments directly, then mine + cluster + privacy + report
- **raw-comments path**: the user gives a comments JSON or CSV file -> skip browser work and only run mining + clustering + privacy + evaluation + full user-insight reporting

### 5. Run the integrated pipeline

#### Topic path

```bash
python3 -m scripts.pipeline.run_pipeline \
  --topic "<topic>" \
  --fetch-mode auto \
  --keywords "kw1,kw2,kw3" \
  --config "./my-config.json" \
  --resume \
  --login-mode cdp \
  --cdp-url http://127.0.0.1:9222 \
  --save-dir "<output-dir>"
```

#### Note URL path

```bash
python3 -m scripts.pipeline.run_pipeline \
  --topic "<topic>" \
  --note-url "https://www.xiaohongshu.com/explore/...?...xsec_token=..." \
  --fetch-mode auto \
  --save-dir "<output-dir>"
```

### 6. Read these generated artifacts before answering

Always inspect these default `lean` outputs first:

- `filtered_comment.json`
- `signal_comments.csv` (human-readable CSV)
- `final-user-insight-report.md`

If the run is configured with `reporting.output_mode=full`, you can also inspect:

- `effective_config.json`
- `run_state.json`
- `candidate_notes.json`
- `candidate_notes.md`
- `cross_note_clusters.json`
- `signal_summary.json`
- `funnel_metrics.json`
- `privacy_audit.json`
- `evaluation_report.json`
- `evaluation_report.md`
- `per_note_report.md`
- `cross_notes_insights.md`
- `persona_report.md`
- `user_insight_report.md`
- `handoff_checklist.md`
- `report_bundle.md`

### 7. Use the embedded user-insight layer

This skill fully embeds the `user-insight` references under:

- `references/user-insight/workflows/`
- `references/user-insight/knowledge/`
- `references/user-insight/templates/`

Read them when you need to interpret or explain the report structure:

- `references/user-insight/workflows/canvas-insight.md`
- `references/user-insight/workflows/full-pipeline.md`
- `references/user-insight/knowledge/demand-scoring.md`
- `references/user-insight/templates/insight-canvas.md`
- `references/user-insight/templates/persona-report.md`
- `references/user-insight/templates/handoff-checklist.md`

## Rules

- ignore unknown config keys and inspect `_meta.ignored_unknown_keys` in `effective_config.json`
- prefer the mcp route when both mcp and playwright are possible
- keep true demand and pseudo demand separate
- quote real comments when making a claim
- when evidence is weak, write `【数据不足】`
- keep user ids hashed or omitted in final outputs
- run `scripts.analysis.privacy_guard` or the integrated pipeline before sharing artifacts outside the run directory
- use `run_state.json` and checkpoints for resume rather than recrawling completed notes
- do not claim online crawling succeeded unless the final `filtered_comment.json` / `signal_comments.csv` in this run was actually generated
