#!/usr/bin/env python3
"""Helpers for loading expert-distiller manifests and resources."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
REFERENCES = ROOT / 'references'
MANIFESTS = REFERENCES / 'manifests'


def resource_path(relative_path: str) -> Path:
    return ROOT / relative_path


def _load_json(relative_path: str) -> Any:
    path = resource_path(relative_path)
    return json.loads(path.read_text(encoding='utf-8'))


@lru_cache(maxsize=1)
def load_role_manifest() -> list[dict]:
    return _load_json('references/manifests/role-manifest.json')


@lru_cache(maxsize=1)
def load_combo_manifest() -> list[dict]:
    return _load_json('references/manifests/combo-manifest.json')


@lru_cache(maxsize=1)
def load_framework_manifest() -> list[dict]:
    return _load_json('references/manifests/framework-manifest.json')


@lru_cache(maxsize=1)
def load_output_manifest() -> list[dict]:
    return _load_json('references/manifests/output-manifest.json')


@lru_cache(maxsize=1)
def load_scenario_manifest() -> list[dict]:
    return _load_json('references/manifests/scenario-manifest.json')


@lru_cache(maxsize=1)
def load_mode_manifest() -> list[dict]:
    return _load_json('references/manifests/mode-manifest.json')


@lru_cache(maxsize=1)
def load_workflow_manifest() -> list[dict]:
    return _load_json('references/manifests/workflow-manifest.json')


@lru_cache(maxsize=1)
def role_lookup() -> dict[str, dict]:
    return {str(item['role']): item for item in load_role_manifest()}


@lru_cache(maxsize=1)
def combo_lookup() -> dict[frozenset[str], dict]:
    lookup: dict[frozenset[str], dict] = {}
    for item in load_combo_manifest():
        roles = frozenset(str(role) for role in item.get('roles', []))
        if roles:
            lookup[roles] = item
    return lookup


@lru_cache(maxsize=1)
def framework_lookup() -> dict[str, dict]:
    return {str(item['framework']): item for item in load_framework_manifest()}


@lru_cache(maxsize=1)
def output_lookup() -> dict[str, dict]:
    return {str(item['output']): item for item in load_output_manifest()}


@lru_cache(maxsize=1)
def scenario_lookup() -> dict[str, dict]:
    return {str(item['scenario']): item for item in load_scenario_manifest()}


@lru_cache(maxsize=1)
def mode_lookup() -> dict[str, dict]:
    return {str(item['mode']): item for item in load_mode_manifest()}


@lru_cache(maxsize=1)
def workflow_lookup() -> dict[str, dict]:
    return {str(item['workflow']): item for item in load_workflow_manifest()}


def dedupe_preserve(items: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered
