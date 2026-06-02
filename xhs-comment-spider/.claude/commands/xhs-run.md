---
description: Choose the XHS input route, ensure local xiaohongshu-mcp is running, and run the repository pipeline
argument-hint: "[topic <主题>] | [note-url <URL...>] | [raw-comments <JSON/CSV路径>]"
allowed-tools: Read, Write, Bash, AskUserQuestion
---

You are operating inside the `xhs-comment-crawl` repository.

Interpret `$ARGUMENTS` as:

- `topic <主题或关键词>`: run discovery + crawl + mining + reporting
- `note-url <一个或多个 URL>`: skip discovery and crawl the specified notes directly
- `raw-comments <JSON/CSV 路径>`: skip browser/network work and only run mining + reporting

Fetch engine is fixed to **local xiaohongshu-mcp** (`--fetch-mode mcp`). If the service is not running, start it locally before running the pipeline. Do not use Playwright or CDP routes.

Default behavior:

- If the user provides plain text without a route prefix, treat it as `topic`.
- If the user provides no usable arguments, ask them to choose `topic`, `note-url`, or `raw-comments`.

Before execution, collect the minimum required inputs:

1. If route is `topic` and no topic/keywords were provided, ask:
   `请选择运行路径。你可以输入：topic <主题/关键词>、note-url <笔记URL>、raw-comments <JSON/CSV路径>。默认直接输入 topic <主题> 即可。`
2. If route is `note-url` and no URL was provided, ask:
   `你选择的是 note-url 路径，请补充一条或多条小红书笔记 URL。`
3. If route is `raw-comments` and no file path was provided, ask:
   `你选择的是 raw-comments 路径，请补充评论 JSON 或 CSV 文件路径。`

MCP readiness rules (apply to `topic` and `note-url`; skip for `raw-comments`):

1. Run `python -m scripts.runtime.status --json` and read `mcp_running`, `xhs_logged_in_mcp`, and `mcp_comment_crawl_route_available`.
2. If `mcp_running` is false, run `python -m scripts.runtime.start_mcp` and re-check status.
3. If `xhs_logged_in_mcp` is still false after MCP is up, ask the user to complete login on the local xiaohongshu-mcp service and retry status.
4. Only proceed to the pipeline once `mcp_comment_crawl_route_available` is true.

Route mapping:

- `topic <text>`:
  `python -m scripts.pipeline.run_pipeline --topic "<text>" --fetch-mode mcp --resume`
- `note-url <url1> <url2> ...`:
  `python -m scripts.pipeline.run_pipeline --note-url "<url1>" --note-url "<url2>" --fetch-mode mcp --resume`
- `raw-comments <path>` (does not need MCP):
  `python -m scripts.pipeline.run_pipeline --comments-file "<path>" --resume`

When replying to the user, briefly restate:

- selected route
- MCP readiness result (started locally / already running / still not logged in)
- required remaining inputs, if any
- exact command that will be run once inputs are complete
