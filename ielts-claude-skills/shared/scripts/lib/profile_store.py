from .schema import validate_profile
from .store import write_json


DEFAULT_PROFILE = {
    "schema_version": "4.1",
    "exam_type": "unknown",
    "target": {
        "overall": 7.0,
        "listening": 7.0,
        "reading": 7.0,
        "writing": 6.5,
        "speaking": 6.5
    },
    "current": {
        "listening": 6.0,
        "reading": 6.0,
        "writing": 6.0,
        "speaking": 6.0
    },
    "exam_date": None,
    "weekly_hours": 10,
    "language": "zh"
}


def load_profile(path):
    profile_path = path / "profile.json"
    if not profile_path.exists():
        return None
    import json
    return json.loads(profile_path.read_text(encoding="utf-8"))


def init_profile(path, overwrite=False):
    profile_path = path / "profile.json"
    if profile_path.exists() and not overwrite:
        return load_profile(path)
    write_json(profile_path, DEFAULT_PROFILE)
    return DEFAULT_PROFILE


def update_profile(path, updates):
    profile = load_profile(path) or init_profile(path)
    for key, value in updates.items():
        if value is None:
            continue
        parts = key.split(".")
        target = profile
        for part in parts[:-1]:
            target = target.setdefault(part, {})
        target[parts[-1]] = value
    errors = validate_profile(profile)
    if errors:
        raise ValueError("; ".join(errors))
    write_json(path / "profile.json", profile)
    return profile


def score_gaps(profile):
    if not profile:
        return {}
    target = profile.get("target", {})
    current = profile.get("current", {})
    gaps = {}
    for module in ("listening", "reading", "writing", "speaking"):
        if isinstance(target.get(module), (int, float)) and isinstance(current.get(module), (int, float)):
            gaps[module] = max(0.0, target[module] - current[module])
    return gaps
