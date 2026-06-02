# Data Privacy and Local Storage

Claude Code version stores IELTS learning data locally by default:

```text
~/.ielts/
```

Files may include:

- `profile.json`
- `config.json`
- `events.jsonl`
- exported reports
- migration backups

Rules:

- The scripts do not intentionally upload data to cloud services.
- ChatGPT-style usage does not automatically write local files.
- Do not save passport numbers, candidate numbers, addresses, phone numbers, or other sensitive identifiers.
- Essays and speaking stories may contain personal details; keep only what you are comfortable storing.
- Use `export_events.py` to export records before moving machines.
- Delete `~/.ielts/` manually if you want to remove local records.

When reporting results, distinguish between:

- generated feedback
- saved local records
- validated JSONL store state
