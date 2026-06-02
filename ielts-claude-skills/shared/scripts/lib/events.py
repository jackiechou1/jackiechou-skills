from copy import deepcopy

from .schema import validate_event
from .store import now_iso


def top_level_list(event, key):
    value = event.get(key, [])
    return value if isinstance(value, list) else []


def get_error_tags(event):
    diagnosis = event.get("diagnosis")
    if isinstance(diagnosis, dict) and isinstance(diagnosis.get("error_tags"), list):
        return diagnosis["error_tags"]
    return top_level_list(event, "error_tags")


def get_evidence(event):
    diagnosis = event.get("diagnosis")
    if isinstance(diagnosis, dict) and isinstance(diagnosis.get("evidence"), list):
        return diagnosis["evidence"]
    return top_level_list(event, "evidence")


def get_next_actions(event):
    actions = event.get("actions")
    if isinstance(actions, dict) and isinstance(actions.get("next_actions"), list):
        return actions["next_actions"]
    return top_level_list(event, "next_actions")


def get_review_trigger(event):
    actions = event.get("actions")
    if isinstance(actions, dict) and isinstance(actions.get("review_trigger"), list):
        return actions["review_trigger"]
    return top_level_list(event, "review_trigger")


def score_signal(event):
    score = event.get("score")
    if not isinstance(score, dict):
        return None
    rng = score.get("overall_range") or score.get("range")
    if isinstance(rng, list) and len(rng) == 2:
        return f"{rng[0]}-{rng[1]} ({score.get('confidence', 'unknown')})"
    if "overall" in score:
        return f"{score['overall']} ({score.get('confidence', 'unknown')})"
    return None


def normalize_event(event):
    if not isinstance(event, dict):
        raise ValueError("event must be a JSON object")
    if event.get("schema_version") in {"4.0", "4.1"}:
        normalized = deepcopy(event)
        normalized.setdefault("schema_version", "4.1")
        normalized.setdefault("created_at", now_iso())
        normalized.setdefault("source", {})
        normalized.setdefault("diagnosis", {})
        normalized.setdefault("actions", {})
        errors = validate_event(normalized)
        if errors:
            raise ValueError("; ".join(errors))
        return normalized

    raw = deepcopy(event)
    score = deepcopy(raw.get("score", {})) if isinstance(raw.get("score"), dict) else {}
    if "range" in score and "overall_range" not in score:
        score["overall_range"] = score.pop("range")
    subscores = score.get("subscores")
    if isinstance(subscores, dict):
        rename = {"TR_or_TA": "TR_TA"}
        for old, new in rename.items():
            if old in subscores and new not in subscores:
                subscores[new] = subscores.pop(old)
    normalized = {
        "schema_version": "4.1",
        "event_type": raw.get("event_type"),
        "module": raw.get("module"),
        "created_at": raw.get("created_at") or now_iso(),
        "source": raw.get("source") if isinstance(raw.get("source"), dict) else {"material": raw.get("source", "unknown")},
        "score": score,
        "diagnosis": {
            "primary_blocker": raw.get("primary_blocker"),
            "error_tags": top_level_list(raw, "error_tags"),
            "evidence": top_level_list(raw, "evidence")
        },
        "actions": {
            "next_actions": top_level_list(raw, "next_actions"),
            "review_trigger": top_level_list(raw, "review_trigger")
        },
        "legacy": {
            "original_schema_version": raw.get("schema_version", "3.1"),
            "raw_event": raw
        }
    }
    errors = validate_event(normalized)
    if errors:
        raise ValueError("; ".join(errors))
    return normalized
