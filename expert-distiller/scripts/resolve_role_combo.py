#!/usr/bin/env python3
"""Resolve combo role metadata for debate ordering and tension points."""
from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass

from parse_slash_command import parse_style
from skill_manifest import combo_lookup


COMBO_LOOKUP = combo_lookup()


@dataclass
class ComboResolution:
    style: str
    recognized: bool
    role_count: int
    is_panel: bool
    order: list[str]
    mission: str
    tensions: list[str]
    arbitration_variables: list[str]
    focus_questions: list[str]
    deliverables: list[str]
    frameworks: list[str]
    workflow: str
    output_contracts: list[str]
    required_flags: dict



def resolve(style: str) -> ComboResolution:
    parsed = parse_style(style)
    roles = parsed.roles
    key = frozenset(roles)
    data = COMBO_LOOKUP.get(key)
    if data:
        order = list(data.get('order', roles))
        return ComboResolution(
            style='+'.join(order),
            recognized=True,
            role_count=len(order),
            is_panel=bool(data.get('panel')),
            order=order,
            mission=str(data.get('mission', '')).strip(),
            tensions=list(data.get('tensions', [])),
            arbitration_variables=list(data.get('arbitration_variables', [])),
            focus_questions=list(data.get('focus_questions', [])),
            deliverables=list(data.get('deliverables', [])),
            frameworks=list(data.get('frameworks', [])),
            workflow=str(data.get('workflow', '')).strip(),
            output_contracts=list(data.get('output_contracts', [])),
            required_flags=dict(data.get('required_flags', {})),
        )
    return ComboResolution(
        style='+'.join(roles),
        recognized=False,
        role_count=len(roles),
        is_panel=len(roles) == 3,
        order=roles,
        mission='jointly arbitrate a problem with different goal functions',
        tensions=['目标函数不同，需要显式权衡'],
        arbitration_variables=['哪一个目标函数本轮权重最高', '哪些约束不能被牺牲', '能否通过更小范围降低冲突'],
        focus_questions=['双方或多方主要分歧是什么', '哪些变量权重最高', '如何缩小范围求解'],
        deliverables=['一句话判断', '关键冲突', '下一步'],
        frameworks=['debate-framework', 'fusion-framework'],
        workflow='role-debate-to-fusion-loop' if len(roles) == 2 else 'panel-debate-to-fusion-loop',
        output_contracts=['role-debate-output', 'fusion-output'] if len(roles) == 2 else ['panel-debate-output', 'fusion-output'],
        required_flags={'stage_gate': False, 'execution_gate': False},
    )



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('style')
    args = parser.parse_args()
    print(json.dumps(asdict(resolve(args.style)), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
