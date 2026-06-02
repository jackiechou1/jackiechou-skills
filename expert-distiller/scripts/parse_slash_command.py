#!/usr/bin/env python3
"""Parse /slash style commands for the expert-distiller skill."""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass
from typing import List

from skill_manifest import combo_lookup, role_lookup


ROLE_LOOKUP = role_lookup()
COMBO_LOOKUP = combo_lookup()
VALID = set(ROLE_LOOKUP)
ALIASES: dict[str, str] = {}
for role_name, spec in ROLE_LOOKUP.items():
    ALIASES[role_name] = role_name
    for alias in spec.get('aliases', []):
        ALIASES[str(alias).strip().lower()] = role_name
PRESETS = set(COMBO_LOOKUP)
CANONICAL_ORDER = {roles: list(spec.get('order', [])) for roles, spec in COMBO_LOOKUP.items()}


@dataclass
class ParsedSlash:
    raw: str
    style: str
    roles: List[str]
    role_count: int
    is_combo: bool
    is_panel: bool
    is_preset_combo: bool
    fallback_used: bool



def normalize_token(token: str) -> str:
    token = token.strip().lower().replace(' ', '')
    return ALIASES.get(token, token)



def _split_roles(cleaned: str) -> list[str]:
    pieces = [normalize_token(p) for p in re.split(r'[+,]', cleaned) if p.strip()]
    deduped: list[str] = []
    for piece in pieces:
        if piece not in deduped:
            deduped.append(piece)
    return deduped



def parse_style(style: str) -> ParsedSlash:
    raw = style
    cleaned = style.strip().lower()
    if not cleaned:
        return ParsedSlash(raw=raw, style='expert', roles=['expert'], role_count=1, is_combo=False, is_panel=False, is_preset_combo=False, fallback_used=True)
    parts = _split_roles(cleaned)
    if len(parts) == 1 and parts[0] in VALID:
        return ParsedSlash(raw=raw, style=parts[0], roles=parts, role_count=1, is_combo=False, is_panel=False, is_preset_combo=False, fallback_used=False)
    if 2 <= len(parts) <= 3 and all(p in VALID for p in parts):
        key = frozenset(parts)
        ordered = CANONICAL_ORDER.get(key, parts)
        preset = key in PRESETS
        return ParsedSlash(
            raw=raw,
            style='+'.join(ordered),
            roles=ordered,
            role_count=len(ordered),
            is_combo=True,
            is_panel=len(ordered) == 3,
            is_preset_combo=preset,
            fallback_used=False,
        )
    return ParsedSlash(raw=raw, style='expert', roles=['expert'], role_count=1, is_combo=False, is_panel=False, is_preset_combo=False, fallback_used=True)



def extract_from_text(text: str) -> str:
    match = re.search(r'/slash\s+([A-Za-z][A-Za-z0-9_\- +,]*)', text, flags=re.IGNORECASE)
    return match.group(1).strip() if match else 'expert'



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('text', nargs='?', default='')
    parser.add_argument('--style', default='')
    args = parser.parse_args()
    source = args.style or extract_from_text(args.text)
    parsed = parse_style(source)
    print(json.dumps(asdict(parsed), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
