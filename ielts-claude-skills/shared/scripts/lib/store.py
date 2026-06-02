import json
from datetime import datetime, timezone
from pathlib import Path

from .paths import APP_VERSION, SCHEMA_VERSION, ensure_store


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def read_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def read_jsonl(path: Path):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        out.append(json.loads(line))
    return out


def append_jsonl(path: Path, item) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")


def init_store(path: Path) -> dict:
    ensure_store(path)
    events_path = path / "events.jsonl"
    if not events_path.exists():
        events_path.write_text("", encoding="utf-8")
    config_path = path / "config.json"
    if not config_path.exists():
        write_json(config_path, {
            "app_version": APP_VERSION,
            "schema_version": SCHEMA_VERSION,
            "created_at": now_iso(),
            "data_dir": str(path)
        })
    return {
        "store_dir": str(path),
        "events": str(events_path),
        "config": str(config_path),
        "profile": str(path / "profile.json")
    }
