#!/usr/bin/env python3
"""Select the most relevant few-shot examples for the current task."""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from parse_slash_command import parse_style


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_MANIFEST = SCRIPT_DIR.parent / 'references' / 'examples' / 'example-manifest.json'


@dataclass
class ExampleSpec:
    id: str
    file: str
    modes: set[str]
    styles: set[str]
    roles: set[str]
    scenarios: set[str]
    stages: set[str]
    output_contracts: set[str]
    frameworks: set[str]
    interaction_tags: set[str]
    memory_events: set[str]
    goal_tags: set[str]
    role_count: int
    priority: int
    note: str
    complements: set[str]


SPECIAL_COMPLEMENT_TAGS = {'memory', 'repair', 'panel', 'stage-gate', 'execution-gate', 'writeback', 'conflict'}


def csv_set(value: str | list[str] | None) -> set[str]:
    if value is None:
        return set()
    if isinstance(value, list):
        return {str(item).strip() for item in value if str(item).strip()}
    return {part.strip() for part in str(value).split(',') if part.strip()}



def load_manifest(path: Path) -> list[ExampleSpec]:
    payload = json.loads(path.read_text(encoding='utf-8'))
    specs: list[ExampleSpec] = []
    for item in payload:
        specs.append(
            ExampleSpec(
                id=str(item.get('id') or item['file']).strip(),
                file=str(item['file']),
                modes=csv_set(item.get('modes')),
                styles=csv_set(item.get('styles')),
                roles=csv_set(item.get('roles')),
                scenarios=csv_set(item.get('scenarios')),
                stages=csv_set(item.get('stages')),
                output_contracts=csv_set(item.get('output_contracts')),
                frameworks=csv_set(item.get('frameworks')),
                interaction_tags=csv_set(item.get('interaction_tags')),
                memory_events=csv_set(item.get('memory_events')),
                goal_tags=csv_set(item.get('goal_tags')) | csv_set(item.get('tags')),
                role_count=int(item.get('role_count', len(csv_set(item.get('roles')))) or 0),
                priority=int(item.get('priority', 0) or 0),
                note=str(item.get('note', '')).strip(),
                complements=csv_set(item.get('complements')),
            )
        )
    return specs



def score_example(
    spec: ExampleSpec,
    mode: str,
    style: str,
    roles: set[str],
    scenario: str,
    stage: str,
    output_contracts: set[str],
    frameworks: set[str],
    needs_repair: bool,
    needs_memory: bool,
    needs_stage_gate: bool,
    needs_execution_gate: bool,
    needs_panel: bool,
) -> tuple[int, list[str]]:
    score = 0
    reasons: list[str] = []

    if mode and mode in spec.modes:
        score += 5
        reasons.append(f'mode={mode}')

    if style and style in spec.styles:
        score += 10
        reasons.append(f'style={style}')
    else:
        overlap = roles & spec.roles
        if overlap:
            delta = 2 * len(overlap)
            score += delta
            reasons.append('roles=' + ','.join(sorted(overlap)))
        if roles and spec.roles and roles == spec.roles:
            score += 4
            reasons.append('exact-role-family')

    if scenario and scenario in spec.scenarios:
        score += 6
        reasons.append(f'scenario={scenario}')
    elif scenario == 'general' and 'general' in spec.scenarios:
        score += 2
        reasons.append('general-compatible')

    if stage and stage in spec.stages:
        score += 3
        reasons.append(f'stage={stage}')

    output_overlap = output_contracts & spec.output_contracts
    if output_overlap:
        score += 2 * len(output_overlap)
        reasons.append('outputs=' + ','.join(sorted(output_overlap)))

    framework_overlap = frameworks & spec.frameworks
    if framework_overlap:
        score += len(framework_overlap)
        reasons.append('frameworks=' + ','.join(sorted(framework_overlap)))

    if needs_panel and 'panel' in spec.interaction_tags:
        score += 4
        reasons.append('panel')
    if needs_repair and ({'repair'} & (spec.interaction_tags | spec.goal_tags)):
        score += 4
        reasons.append('repair')
    if needs_memory and spec.memory_events:
        score += 4
        reasons.append('memory=' + ','.join(sorted(spec.memory_events)))
    if needs_stage_gate and ('stage-gate' in spec.goal_tags or stage in spec.stages or 'gate' in spec.interaction_tags):
        score += 4
        reasons.append('stage-gate')
    if needs_execution_gate and ({'execution-gate', 'rollout', 'rollback'} & spec.goal_tags):
        score += 4
        reasons.append('execution-gate')
    if 'multi-turn' in spec.interaction_tags and (needs_panel or needs_memory or needs_stage_gate or needs_repair):
        score += 1
        reasons.append('multi-turn')

    if roles and spec.role_count and spec.role_count == len(roles):
        score += 1
        reasons.append('role-count-match')

    if spec.priority:
        score += spec.priority
        reasons.append(f'priority={spec.priority}')

    return score, reasons



def feature_set(spec: dict) -> set[str]:
    features: set[str] = set()
    for tag in spec.get('interaction_tags', []):
        features.add(f'interaction:{tag}')
    for tag in spec.get('goal_tags', []):
        features.add(f'goal:{tag}')
    for event in spec.get('memory_events', []):
        features.add(f'memory:{event}')
    for scenario in spec.get('scenarios', []):
        features.add(f'scenario:{scenario}')
    for stage in spec.get('stages', []):
        features.add(f'stage:{stage}')
    for output_name in spec.get('output_contracts', []):
        features.add(f'output:{output_name}')
    return features



def desired_features(
    scenario: str,
    stage: str,
    output_contracts: set[str],
    needs_repair: bool,
    needs_memory: bool,
    needs_stage_gate: bool,
    needs_execution_gate: bool,
    needs_panel: bool,
) -> set[str]:
    desired: set[str] = set()
    if scenario:
        desired.add(f'scenario:{scenario}')
    if stage:
        desired.add(f'stage:{stage}')
    for output_name in output_contracts:
        desired.add(f'output:{output_name}')
    if needs_panel:
        desired.add('interaction:panel')
    if needs_repair:
        desired.add('goal:repair')
    if needs_stage_gate:
        desired.add('goal:stage-gate')
    if needs_execution_gate:
        desired.add('goal:execution-gate')
    if needs_memory:
        desired.add('memory:recall')
    return desired



def should_attach_secondary(primary: dict, candidate: dict, desired: set[str]) -> bool:
    if candidate['score'] <= 0:
        return False
    if primary['file'] == candidate['file']:
        return False
    if candidate['score'] + 6 < primary['score']:
        return False
    if candidate['id'] in primary.get('complements', []) or primary['id'] in candidate.get('complements', []):
        return True
    primary_features = feature_set(primary)
    candidate_features = feature_set(candidate)
    missing = desired - primary_features
    adds_missing = bool(candidate_features & missing)
    adds_special = bool({feature.split(':', 1)[-1] for feature in candidate_features - primary_features} & SPECIAL_COMPLEMENT_TAGS)
    return adds_missing or adds_special



def normalize_roles(style: str, roles_csv: str) -> set[str]:
    if roles_csv:
        return csv_set(roles_csv)
    parsed = parse_style(style)
    return set(parsed.roles)



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', default='')
    parser.add_argument('--style', default='expert')
    parser.add_argument('--roles', default='')
    parser.add_argument('--scenario', default='')
    parser.add_argument('--stage', default='')
    parser.add_argument('--output-contracts', default='')
    parser.add_argument('--frameworks', default='')
    parser.add_argument('--needs-repair', action='store_true')
    parser.add_argument('--needs-memory', action='store_true')
    parser.add_argument('--needs-stage-gate', action='store_true')
    parser.add_argument('--needs-execution-gate', action='store_true')
    parser.add_argument('--needs-panel', action='store_true')
    parser.add_argument('--limit', type=int, default=2)
    parser.add_argument('--manifest', default=str(DEFAULT_MANIFEST))
    args = parser.parse_args()

    parsed = parse_style(args.style)
    style = parsed.style
    roles = normalize_roles(style, args.roles)
    needs_panel = args.needs_panel or parsed.is_panel
    outputs = csv_set(args.output_contracts)
    frameworks = csv_set(args.frameworks)
    specs = load_manifest(Path(args.manifest))

    ranked: list[dict] = []
    for spec in specs:
        score, reasons = score_example(
            spec,
            args.mode,
            style,
            roles,
            args.scenario,
            args.stage,
            outputs,
            frameworks,
            args.needs_repair,
            args.needs_memory,
            args.needs_stage_gate,
            args.needs_execution_gate,
            needs_panel,
        )
        if score > 0:
            ranked.append(
                {
                    'id': spec.id,
                    'file': spec.file,
                    'score': score,
                    'note': spec.note,
                    'reasons': reasons,
                    'roles': sorted(spec.roles),
                    'scenarios': sorted(spec.scenarios),
                    'stages': sorted(spec.stages),
                    'output_contracts': sorted(spec.output_contracts),
                    'frameworks': sorted(spec.frameworks),
                    'interaction_tags': sorted(spec.interaction_tags),
                    'memory_events': sorted(spec.memory_events),
                    'goal_tags': sorted(spec.goal_tags),
                    'complements': sorted(spec.complements),
                }
            )

    ranked.sort(key=lambda item: (-item['score'], item['file']))

    selected: list[dict] = []
    desired = desired_features(
        args.scenario,
        args.stage,
        outputs,
        args.needs_repair,
        args.needs_memory,
        args.needs_stage_gate,
        args.needs_execution_gate,
        needs_panel,
    )
    if ranked:
        selected.append(ranked[0])
        if max(args.limit, 1) > 1:
            for candidate in ranked[1:]:
                if should_attach_secondary(selected[0], candidate, desired):
                    selected.append(candidate)
                    break

    result = {
        'mode': args.mode or None,
        'style': style,
        'roles': sorted(roles),
        'scenario': args.scenario or None,
        'stage': args.stage or None,
        'selected': selected,
        'candidate_count': len(ranked),
        'manifest_path': str(Path(args.manifest).resolve()),
        'guidance': '默认读取 1 个主示例；仅当第二个示例能补足 memory、gate、repair、panel 或关键 output contract 时才追加。',
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
