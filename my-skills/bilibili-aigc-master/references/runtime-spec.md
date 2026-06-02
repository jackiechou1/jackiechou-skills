# Runtime Spec

## Project root
Use this structure for each project:

```text
runtime/projects/<project_id>/
├── project_state.yaml
├── run_manifest.yaml
├── 01-intake/
├── 02-strategy/
├── 03-topic/
├── 04-evidence/
├── 05-script/
├── 06-storyboard/
├── 07-visual/
├── 08-voice/
├── 09-qc/
├── 10-edit/
├── 11-title-cover/
├── 12-release/
└── 13-review/
```

## Versioning
Use simple semantic stage versions:
- `v1`
- `v2`
- `v3`

Track per-stage versions in `project_state.yaml` under `versions`.

## run_manifest.yaml
Append an entry per run with:
- timestamp
- stage
- action
- result
- files_created
- compliance_result
- quality_result
- notes

## File discipline
- Never overwrite without incrementing version in state.
- Keep filenames stable; use version metadata inside state, not filename suffixes, unless the user explicitly requests multiple exported variants.
