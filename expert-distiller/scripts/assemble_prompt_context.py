#!/usr/bin/env python3
"""Assemble a prompt pack from an execution plan."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from compile_execution_plan import compile_plan
from plan_memory_retrieval import plan_retrieval
from skill_manifest import ROOT as SKILL_ROOT


def clip_text(text: str, max_chars: int) -> tuple[str, bool]:
    text = text.strip()
    if len(text) <= max_chars:
        return text, False
    clipped = text[:max_chars].rstrip()
    return clipped + '\n...[truncated]', True


def load_file(relative_path: str, max_chars: int) -> dict:
    path = SKILL_ROOT / relative_path
    if not path.exists():
        return {
            'path': relative_path,
            'exists': False,
            'title': relative_path,
            'content': '',
            'truncated': False,
        }
    raw = path.read_text(encoding='utf-8')
    clipped, truncated = clip_text(raw, max_chars)
    title = raw.splitlines()[0].strip() if raw.splitlines() else relative_path
    return {
        'path': relative_path,
        'exists': True,
        'title': title,
        'content': clipped,
        'truncated': truncated,
    }


def build_prompt_markdown(plan_payload: dict, file_sections: list[dict], memory_payload: dict | None) -> str:
    task = plan_payload['task']
    plan = plan_payload['plan']
    lines: list[str] = []
    lines.append('# task object')
    lines.append(json.dumps(task, ensure_ascii=False, indent=2))
    lines.append('')
    lines.append('# route trace')
    route_trace = {
        'entry_route': plan.get('entry_route'),
        'escalation_reasons': plan.get('escalation_reasons', []),
        'workflow': plan.get('workflow'),
        'workflow_file': plan.get('workflow_file'),
        'context_budget': plan.get('context_budget', {}),
    }
    lines.append(json.dumps(route_trace, ensure_ascii=False, indent=2))
    lines.append('')
    lines.append('# execution plan')
    execution_summary = {
        'workflow': plan['workflow'],
        'workflow_file': plan.get('workflow_file'),
        'roles': plan['roles'],
        'frameworks': plan['frameworks'],
        'output_contracts': plan['output_contracts'],
        'memory_policy': plan['memory_policy'],
        'example_policy': plan['example_policy'],
    }
    lines.append(json.dumps(execution_summary, ensure_ascii=False, indent=2))
    lines.append('')

    for section in file_sections:
        lines.append(f"## resource: {section['path']}")
        if not section['exists']:
            lines.append('[missing resource]')
        else:
            lines.append(section['content'])
        lines.append('')

    if memory_payload and memory_payload.get('selected'):
        lines.append('# selected memory cards')
        for item in memory_payload['selected']:
            card = item['card']
            detail = item['score_detail']
            lines.append(f"## memory: {card.get('card_id') or card.get('title')}")
            lines.append(json.dumps({'card': card, 'score_detail': detail}, ensure_ascii=False, indent=2))
            lines.append('')

    return '\n'.join(lines).strip() + '\n'


def assemble(
    query: str,
    style: str = '',
    mode: str = '',
    scenario: str = '',
    stage: str = '',
    plan_file: str = '',
    cards_file: str = '',
    max_chars_per_file: int = 2400,
    memory_limit: int = 3,
) -> dict:
    if plan_file:
        plan_payload = json.loads(Path(plan_file).read_text(encoding='utf-8'))
    else:
        plan_payload = compile_plan(query, style, mode, scenario, stage)

    task = plan_payload['task']
    plan = plan_payload['plan']
    file_sections = [load_file(item['path'], max_chars_per_file) for item in plan.get('context_files', [])]

    memory_payload = None
    memory_policy = plan.get('memory_policy', {})
    if cards_file and memory_policy.get('enabled'):
        memory_payload = plan_retrieval(
            task['query'],
            cards_file,
            mode=task['mode'],
            limit=memory_limit,
            scenario=task['scenario'],
            stage=task['stage'],
            roles=task['roles'],
            require_scenario_match=bool(memory_policy.get('scenario_match_required')),
            require_stage_match=bool(memory_policy.get('stage_match_required')),
            goal_match_required=bool(memory_policy.get('goal_match_required')),
        )

    prompt_markdown = build_prompt_markdown(plan_payload, file_sections, memory_payload)
    missing_files = [item['path'] for item in file_sections if not item['exists']]
    meta = {item['path']: item for item in plan.get('context_files', [])}
    loaded_files = [
        {
            'path': item['path'],
            'exists': item['exists'],
            'title': item['title'],
            'truncated': item['truncated'],
            'category': meta.get(item['path'], {}).get('category', ''),
            'reason': meta.get(item['path'], {}).get('reason', ''),
        }
        for item in file_sections
    ]
    return {
        'task': task,
        'plan_summary': {
            'scenario': task.get('scenario'),
            'stage': task.get('stage'),
            'entry_route': plan.get('entry_route'),
            'escalation_reasons': plan.get('escalation_reasons', []),
            'workflow': plan.get('workflow'),
            'workflow_file': plan.get('workflow_file'),
            'roles': plan.get('roles', []),
            'frameworks': plan.get('frameworks', []),
            'output_contracts': plan.get('output_contracts', []),
            'memory_enabled': bool(memory_policy.get('enabled')),
            'example_files': [item['file'] for item in plan.get('example_policy', {}).get('selected', [])],
        },
        'assembly_order': [item['path'] for item in plan.get('context_files', [])],
        'loaded_files': loaded_files,
        'missing_files': missing_files,
        'memory_selection': memory_payload,
        'prompt_markdown': prompt_markdown,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('query')
    parser.add_argument('--style', default='')
    parser.add_argument('--mode', default='')
    parser.add_argument('--scenario', default='')
    parser.add_argument('--stage', default='')
    parser.add_argument('--plan-file', default='')
    parser.add_argument('--cards-file', default='')
    parser.add_argument('--max-chars-per-file', type=int, default=2400)
    parser.add_argument('--memory-limit', type=int, default=3)
    args = parser.parse_args()
    result = assemble(
        args.query,
        style=args.style,
        mode=args.mode,
        scenario=args.scenario,
        stage=args.stage,
        plan_file=args.plan_file,
        cards_file=args.cards_file,
        max_chars_per_file=args.max_chars_per_file,
        memory_limit=args.memory_limit,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
