# xhs-comment-crawl architecture

## overall role

this skill is the **orchestrator** that combines:

1. browser login and session persistence
2. explore-page candidate note discovery and deep screening
3. playwright-only comment crawling
4. signal mining for `demand / pain / complaint`
5. a fully embedded `user-insight` reporting layer

## layers

### layer 1 - environment and session
- `scripts/runtime/setup.py`
- `scripts/runtime/status.py`
- `scripts/runtime/login.py`
- `scripts/browser/browser_session.py`

this layer decides whether the skill can run through cdp, system browser, bundled playwright browser, or only through offline comments.

### layer 2 - browser discovery
- `scripts/discovery/discover_explore.py`

this layer opens `https://www.xiaohongshu.com/explore`, optionally triggers on-page search, collects visible note cards, then deep-inspects shortlisted notes by reading note text and hot comments before passing candidates downstream.

### layer 3 - playwright-only crawling
- `scripts/crawling/crawl_comments.py`

this layer collects comments without mcp. it uses network-response extraction first, then dom fallback, and writes a normalized `raw_comments.json` file.

### layer 4 - signal mining
- `scripts/analysis/mining_core.py`

this layer runs the l1 rule funnel, optional l2 openai-compatible semantic filtering, five-dimension true-demand scoring, dedupe, csv export, and per-note / cross-note summaries.

### layer 5 - full user-insight embedding
- `scripts/reporting/user_insight_adapter.py`
- `references/user-insight/`

this layer embeds the original `user-insight-skill` resources:

- `workflows/`
- `knowledge/`
- `templates/`

and materializes them into:

- `persona_report.md`
- `user_insight_report.md`
- `final-user-insight-report.md`
- `handoff_checklist.md`

## orchestrator

- `scripts/pipeline/run_pipeline.py`

this file only coordinates the stages:

1. session check / login reuse
2. discovery or direct note selection
3. comment crawl or raw-comment ingest
4. signal mining
5. user-insight reporting
6. final bundle assembly
