# xhs-comment-crawl

A packaged Xiaohongshu **MCP-first with Playwright fallback** comment mining skill that turns login, discovery, note comment crawling, signal filtering, clustering, privacy-safe export, evaluation, and reporting into one reusable workflow.

## What it does

- opens `https://www.xiaohongshu.com/explore` through CDP or Playwright and persists session JSON
- discovers candidate notes through MCP first and can fall back to Playwright Explore discovery
- crawls comments through MCP first and can fall back to Playwright collection
- filters comments into `demand / pain / complaint`
- scores real demand vs pseudo demand with the PRD five-dimension heuristic
- clusters signals across notes into reusable semantic buckets
- exports privacy-safe `filtered_comment.json`, `signal_comments.csv`, and `final-user-insight-report.md`

## Main commands

```bash
python3 -m scripts.runtime.status --json
python3 -m scripts.runtime.setup --only-python --json
python3 -m scripts.runtime.config_center --json
python3 -m scripts.runtime.login --mode cdp --cdp-url http://127.0.0.1:9222
python3 -m scripts.pipeline.run_pipeline --topic "<topic>" --fetch-mode auto --resume --login-mode cdp --cdp-url http://127.0.0.1:9222
python3 -m scripts.pipeline.run_pipeline --note-url "<url>" --fetch-mode mcp --resume --login-mode cdp --cdp-url http://127.0.0.1:9222
python3 -m scripts.pipeline.run_pipeline --comments-file "C:\\data\\comments.json" --resume
```

## Slash command

This repo includes a Claude-style slash command at `.claude/commands/xhs-run.md`.

Examples:

```text
/xhs-run topic 副业
/xhs-run note-url https://www.xiaohongshu.com/explore/xxx
/xhs-run raw-comments C:\data\comments.json
```

Behavior:

- `topic`: default automated path, starts from discovery and continues through crawl, mining, and report
- `note-url`: skips discovery and crawls the specified note URLs directly
- `raw-comments`: skips browser work and only analyzes an existing JSON or CSV comments file
- fetch engine is fixed to local xiaohongshu-mcp (`--fetch-mode mcp`); the slash command will auto-start the service if it is not running
- plain text after `/xhs-run` is treated as `topic`

## Key artifacts

Default `lean` mode keeps only these files under `output/`:

- `filtered_comment.json`
- `signal_comments.csv`
- `final-user-insight-report.md`

If you need the full debug bundle, set `reporting.output_mode` to `full`.
