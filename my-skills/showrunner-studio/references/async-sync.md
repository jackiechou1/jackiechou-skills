# Async Sync

Use async sync when a provider returns a remote job id and finishes later.

## Control-plane rules

- store `remote_job_id` and `remote_status` on the task after submit
- poll `status_endpoint` instead of resubmitting
- convert terminal success or failure into a result manifest
- ingest the result manifest before changing downstream state
- keep retry logic in the showrunner control plane, not in the browser worker

## Expected states

- `submitted`
- `running`
- `succeeded`
- `failed`
