# Worker runtime

Use a file-based queue when the planning runtime and the execution runtime are separate.

## Queue states

- `pending`: ready for an external worker
- `claimed`: currently being handled by a worker
- `results`: worker result manifests waiting to be ingested
- `archive`: processed claim and result records

## Worker lifecycle

1. planner compiles `image_tasks.json` and `video_tasks.json`
2. execution runtime writes queue items
3. worker claims the next task
4. worker creates the asset or submits it to an external platform
5. worker emits a result manifest with `succeeded` or `failed`
6. ingest step folds result manifests back into task state
7. retry step moves retryable tasks back to `planned`

## Result manifest requirements

- `task_id`
- `kind`
- `status`
- `worker_id`
- `output_path` when successful
- `reason` when failed
- `payload.retryable` for failures

## Design rule

Do not let browser automation workers rewrite upstream planning artifacts. Workers may only read queued task payloads and write result manifests.

## Worker loop harness

A lightweight worker loop may claim pending tasks, emit result manifests, ingest them, and archive claims. Use this to simulate or prototype browser automation before implementing a production worker.
