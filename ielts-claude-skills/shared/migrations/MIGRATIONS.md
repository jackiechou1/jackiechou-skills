# Migrations

## v3.1 to v4.1

Use:

```bash
python shared/migrations/migrate_v3_1_to_v4.py --dry-run
python shared/migrations/migrate_v3_1_to_v4.py --apply
```

Rules:

- Never overwrite original data without a backup.
- Backups are written to `~/.ielts/backups/`.
- v3.1 fields are mapped into v4.1 `source`, `score`, `diagnosis`, and `actions`.
- Original raw event is preserved under `legacy.raw_event`.
