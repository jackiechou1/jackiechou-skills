#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from scripts.shared._common import find_skill_root, save_json


DEFAULT_RELATIVE = Path("config/defaults.json")
KEYWORDS_RELATIVE = Path("config/keywords.json")


def _load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def _deep_merge(base: Any, override: Any) -> Any:
    if isinstance(base, dict) and isinstance(override, dict):
        merged = dict(base)
        for key, value in override.items():
            merged[key] = _deep_merge(merged.get(key), value)
        return merged
    if override is None:
        return base
    return override


def _set_path(config: dict[str, Any], dotted_key: str, value: Any) -> None:
    cursor = config
    parts = dotted_key.split(".")
    for part in parts[:-1]:
        if not isinstance(cursor.get(part), dict):
            cursor[part] = {}
        cursor = cursor[part]
    cursor[parts[-1]] = value


def _prune_unknown_keys(override: Any, schema: Any, prefix: str = "") -> tuple[Any, list[str]]:
    if not isinstance(override, dict) or not isinstance(schema, dict):
        return override, []
    cleaned: dict[str, Any] = {}
    unknown: list[str] = []
    for key, value in override.items():
        dotted = f"{prefix}.{key}" if prefix else key
        if key not in schema:
            unknown.append(dotted)
            continue
        schema_value = schema.get(key)
        if isinstance(value, dict) and isinstance(schema_value, dict):
            nested_value, nested_unknown = _prune_unknown_keys(value, schema_value, dotted)
            cleaned[key] = nested_value
            unknown.extend(nested_unknown)
            continue
        cleaned[key] = value
    return cleaned, unknown


def _schema_for_validation(defaults: dict[str, Any], keywords: dict[str, Any]) -> dict[str, Any]:
    return _deep_merge(defaults, {"signals": {"keywords": keywords}})


def load_effective_config(
    user_config_path: str = "",
    cli_overrides: dict[str, Any] | None = None,
    skill_root: Path | None = None,
) -> dict[str, Any]:
    root = skill_root or find_skill_root()
    defaults_path = root / DEFAULT_RELATIVE
    keywords_path = root / KEYWORDS_RELATIVE
    defaults = _load_json(defaults_path, {})
    keywords = _load_json(keywords_path, {})
    config = _deep_merge(defaults, {"signals": {"keywords": keywords}})
    schema = _schema_for_validation(defaults, keywords)

    ignored_unknown_keys: list[str] = []
    if user_config_path:
        raw_user_config = _load_json(Path(user_config_path).expanduser().resolve(), {})
        if not isinstance(raw_user_config, dict):
            raise ValueError("config file must contain a JSON object")
        cleaned_user_config, ignored_unknown_keys = _prune_unknown_keys(raw_user_config, schema)
        config = _deep_merge(config, cleaned_user_config)

    ignored_cli_overrides: list[str] = []
    for key, value in (cli_overrides or {}).items():
        if value is None:
            continue
        override_object: dict[str, Any] = {}
        _set_path(override_object, key, value)
        cleaned_override, unknown = _prune_unknown_keys(override_object, schema)
        if unknown:
            ignored_cli_overrides.extend(unknown)
            continue
        config = _deep_merge(config, cleaned_override)

    for section in ["runtime", "discovery", "crawling", "signals", "clustering", "privacy", "evaluation", "reporting"]:
        config.setdefault(section, {})
    config.setdefault("signals", {}).setdefault("keywords", keywords)
    config["_meta"] = {
        "skill_root": str(root),
        "defaults_path": str(defaults_path),
        "keywords_path": str(keywords_path),
        "user_config_path": str(Path(user_config_path).expanduser().resolve()) if user_config_path else "",
        "ignored_unknown_keys": ignored_unknown_keys,
        "ignored_cli_overrides": ignored_cli_overrides,
    }
    return config


def save_effective_config(output_path: Path, config: dict[str, Any]) -> Path:
    return save_json(output_path, config)



def main() -> None:
    parser = argparse.ArgumentParser(description="Load xhs-comment-crawl effective config")
    parser.add_argument("--config", default="", help="optional user config JSON")
    parser.add_argument("--out", default="", help="optional path to write effective config")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    config = load_effective_config(user_config_path=args.config)
    if args.out:
        save_effective_config(Path(args.out).expanduser().resolve(), config)
    if args.json or not args.out:
        print(json.dumps(config, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
