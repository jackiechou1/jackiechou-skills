#!/usr/bin/env python3
"""Heuristic scoring for user mastery responses."""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass

@dataclass
class ScoreResult:
    word_count: int
    has_definition_signal: bool
    has_example_signal: bool
    has_transfer_signal: bool
    has_boundary_signal: bool
    mastery_hint: str


def score(text: str) -> ScoreResult:
    token_groups = re.findall(r'[A-Za-z0-9_]+|[一-鿿]', text)
    lowered = text.lower()
    has_definition = any(k in lowered for k in ['是', '意思', '定义', 'because', 'means', '本质'])
    has_example = any(k in lowered for k in ['比如', '例如', 'case', 'example', '举个'])
    has_transfer = any(k in lowered for k in ['如果', '换到', '应用', '迁移', 'in another', '场景'])
    has_boundary = any(k in lowered for k in ['但是', '边界', '不适用', '除非', 'however'])
    signals = sum([has_definition, has_example, has_transfer, has_boundary])
    if len(token_groups) < 12:
        hint = 'likely too shallow'
    elif signals >= 4:
        hint = 'shows robust transferable understanding'
    elif signals == 3:
        hint = 'shows transfer-ready understanding'
    elif signals == 2:
        hint = 'shows partial applied understanding'
    else:
        hint = 'shows basic or incomplete understanding'
    return ScoreResult(len(token_groups), has_definition, has_example, has_transfer, has_boundary, hint)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('text')
    args = parser.parse_args()
    print(json.dumps(asdict(score(args.text)), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
