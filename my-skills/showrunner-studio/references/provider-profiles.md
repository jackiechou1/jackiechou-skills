# Provider Profiles

Use provider profiles as the seam between the showrunner control plane and real platforms.

Recommended profile fields:

- `submit_mode`: `mock`, `browser`, or `http`
- `endpoint`: submit endpoint or API base URL
- `status_endpoint`: async polling URL with a `{job_id}` placeholder when possible
- `async_submit`: whether submit returns a remote job id instead of a finished asset
- `job_id_path`: dotted JSON path for the remote job id
- `remote_status_path`: dotted JSON path for provider status
- `output_url_path`: dotted JSON path for final asset URL
- `browser_entry_url`: browser page for manual or Playwright automation
- `browser_profile`: platform-specific action hints for the worker

Keep routing and response extraction in the profile. Keep secrets in env vars.
