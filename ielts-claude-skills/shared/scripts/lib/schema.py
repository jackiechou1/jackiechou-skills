import json
from pathlib import Path

from .paths import data_path

EVENT_TYPES = {
    "writing_review", "reading_mistake", "listening_mistake", "speaking_practice",
    "vocab_item", "diagnosis", "daily_plan", "weekly_report"
}
MODULES = {"writing", "reading", "listening", "speaking", "vocab", "diagnosis", "router"}
CONFIDENCE = {"low", "medium", "high"}
SCHEMA_VERSIONS = {"4.0", "4.1"}


def load_error_tags():
    return json.loads(data_path("error_tags.json").read_text(encoding="utf-8"))


def is_half_band(value) -> bool:
    return isinstance(value, (int, float)) and 0 <= value <= 9 and abs(value * 2 - round(value * 2)) < 1e-9


def require(condition, message: str, errors: list) -> None:
    if not condition:
        errors.append(message)


def validate_profile(profile: dict) -> list:
    errors = []
    require(isinstance(profile, dict), "profile must be an object", errors)
    if not isinstance(profile, dict):
        return errors
    require(profile.get("schema_version") == "4.1", "profile.schema_version must be 4.1", errors)
    require(profile.get("exam_type") in {"academic", "general", "unknown"}, "profile.exam_type is invalid", errors)
    for block in ("target", "current"):
        value = profile.get(block)
        require(isinstance(value, dict), f"profile.{block} must be an object", errors)
        if isinstance(value, dict):
            for key, score in value.items():
                require(is_half_band(score), f"profile.{block}.{key} must be a valid IELTS half band", errors)
    require(isinstance(profile.get("weekly_hours"), (int, float)), "profile.weekly_hours must be a number", errors)
    require(isinstance(profile.get("language"), str), "profile.language must be a string", errors)
    return errors


def validate_event(event: dict, strict_tags=True) -> list:
    errors = []
    require(isinstance(event, dict), "event must be an object", errors)
    if not isinstance(event, dict):
        return errors
    require(event.get("schema_version") in SCHEMA_VERSIONS, "event.schema_version must be 4.0 or 4.1", errors)
    require(event.get("event_type") in EVENT_TYPES, f"invalid event_type: {event.get('event_type')}", errors)
    require(event.get("module") in MODULES, f"invalid module: {event.get('module')}", errors)
    require(isinstance(event.get("source"), dict), "event.source must be an object", errors)
    require(isinstance(event.get("diagnosis"), dict), "event.diagnosis must be an object", errors)
    require(isinstance(event.get("actions"), dict), "event.actions must be an object", errors)
    score = event.get("score")
    if score is not None:
        require(isinstance(score, dict), "event.score must be an object when present", errors)
        if isinstance(score, dict):
            confidence = score.get("confidence")
            if confidence is not None:
                require(confidence in CONFIDENCE, "score.confidence must be low, medium, or high", errors)
            rng = score.get("overall_range")
            if rng is not None:
                require(isinstance(rng, list) and len(rng) == 2 and all(is_half_band(x) for x in rng), "score.overall_range must be two valid half bands", errors)
    tags = []
    diagnosis = event.get("diagnosis")
    if isinstance(diagnosis, dict):
        tags = diagnosis.get("error_tags", [])
        require(isinstance(tags, list), "diagnosis.error_tags must be a list", errors)
    if strict_tags and isinstance(tags, list):
        known = load_error_tags()
        for tag in tags:
            require(tag in known, f"unknown error tag: {tag}", errors)
    actions = event.get("actions")
    if isinstance(actions, dict):
        for key in ("next_actions", "review_trigger"):
            if key in actions:
                require(isinstance(actions[key], list), f"actions.{key} must be a list", errors)
    return errors
