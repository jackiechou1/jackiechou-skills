# Runtime modes

## 1. mock mode
Use this mode for local end-to-end validation.

Behavior:
- create placeholder png or mp4 outputs
- write request metadata sidecars
- mark task status as `mock_completed`

## 2. browser mode
Use this mode when the target platform is easier to drive through Playwright or a web worker than through a public API.

Behavior:
- write one queue file per task into `80_queue/`
- keep `expected_output` stable
- let an external browser worker consume the queue later

Typical use:
- jimeng image or video generation when your production path depends on web automation

## 3. http mode
Use this mode when you already have a stable JSON endpoint.

Behavior:
- submit one JSON request per task
- store raw response metadata beside the expected output path
- mark task status as `submitted` or `failed`

## Recommendation
Keep the planning layer provider-agnostic. Only the runtime adapter should know whether a task runs in mock, browser, or http mode.
