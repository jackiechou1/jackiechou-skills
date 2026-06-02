#!/usr/bin/env python3
"""Compile user intent into an execution plan for expert-distiller."""
from __future__ import annotations

import argparse
import json
import re
from typing import Iterable

from parse_slash_command import extract_from_text, parse_style
from resolve_role_combo import resolve as resolve_combo
from select_example_context import DEFAULT_MANIFEST, load_manifest, score_example, should_attach_secondary
from skill_manifest import (
    combo_lookup,
    dedupe_preserve,
    framework_lookup,
    mode_lookup,
    output_lookup,
    role_lookup,
    scenario_lookup,
    workflow_lookup,
)


ROLE_LOOKUP = role_lookup()
COMBO_LOOKUP = combo_lookup()
MODE_LOOKUP = mode_lookup()
SCENARIO_LOOKUP = scenario_lookup()
FRAMEWORK_LOOKUP = framework_lookup()
OUTPUT_LOOKUP = output_lookup()
WORKFLOW_LOOKUP = workflow_lookup()

GENERIC_STAGE_ALIASES = {
    'explore': ['explore', '探索', 'discovery', '初期'],
    'validate': ['validate', '验证', 'pilot', 'poc', '试点'],
    'commit': ['commit', '投入', '加码', 'launch', '上线'],
    'scale': ['scale', '放大', '扩张', '推广'],
    'prune': ['prune', 'kill', 'stop', '停止', '止损', 'rollback', '回滚'],
    'design': ['design', '设计', '方案'],
    'repair': ['repair', '纠偏', '纠错'],
    'transfer': ['transfer', '迁移', '应用'],
}


def strip_slash_query(text: str) -> str:
    return re.sub(r'/slash\s+[A-Za-z][A-Za-z0-9_\- +,]*', '', text, flags=re.IGNORECASE).strip()


def text_contains(text: str, patterns: Iterable[str]) -> int:
    lowered = text.lower()
    score = 0
    for pattern in patterns:
        normalized = str(pattern).strip().lower()
        if normalized and normalized in lowered:
            score += 1
    return score



def infer_mode(query: str, parsed_style, explicit_mode: str = '') -> str:
    explicit = explicit_mode.strip().lower()
    if explicit in MODE_LOOKUP:
        return explicit

    text = strip_slash_query(query).lower()
    scores = {mode: 0 for mode in MODE_LOOKUP}
    for mode_name, spec in MODE_LOOKUP.items():
        scores[mode_name] += text_contains(text, spec.get('aliases', [])) * 3

    if parsed_style.style == 'teacher':
        scores['teach'] += 4
    if 'teacher' in parsed_style.roles and parsed_style.role_count >= 2:
        scores['teach'] += 3
        scores['learn'] += 1
    if 'analyzer' in parsed_style.roles:
        scores['analyze'] += 2
    if parsed_style.is_combo:
        scores['decision'] += 2
        scores['synthesize'] += 1
    if parsed_style.is_panel:
        scores['synthesize'] += 2
    if any(token in text for token in ['该不该', '是否要', '选择', '下注', '优先级', 'should']):
        scores['decision'] += 5
    if any(token in text for token in ['讲', '解释', '没懂', '换个例子', 'explain']):
        scores['teach'] += 4
    if any(token in text for token in ['考考我', '纠错', '迁移题', 'quiz', 'drill']):
        scores['drill'] += 5
    if any(token in text for token in ['学习路径', '冲刺', '学会', '掌握', 'learn']):
        scores['learn'] += 4
    if any(token in text for token in ['综合', '共识', '分歧', 'synthesize']):
        scores['synthesize'] += 4
    if any(token in text for token in ['分析', '拆解', '论证', 'analyze']):
        scores['analyze'] += 4
    if any(token in text for token in ['提炼', '总结', '20%', 'distill', 'summary']):
        scores['distill'] += 4

    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    top_mode, top_score = ranked[0]
    return top_mode if top_score > 0 else 'distill'



def infer_artifact_type(query: str) -> str:
    lowered = query.lower()
    if any(token in lowered for token in ['paper', '论文']):
        return 'paper'
    if any(token in lowered for token in ['report', '报告', 'memo', '备忘']):
        return 'report'
    if any(token in lowered for token in ['transcript', '会议纪要', '访谈', 'recording']):
        return 'transcript'
    if any(token in lowered for token in ['code', '代码', 'api', '架构', 'system design']):
        return 'code'
    if any(token in lowered for token in ['article', '文章', 'blog']):
        return 'article'
    return 'generic'



def infer_scenario(query: str, roles: list[str], mode: str, explicit_scenario: str = '') -> tuple[str, dict]:
    explicit = explicit_scenario.strip().lower()
    if explicit in SCENARIO_LOOKUP:
        return explicit, SCENARIO_LOOKUP[explicit]

    lowered = strip_slash_query(query).lower()
    scores: dict[str, int] = {name: 0 for name in SCENARIO_LOOKUP}
    role_set = set(roles)
    for scenario_name, spec in SCENARIO_LOOKUP.items():
        scores[scenario_name] += text_contains(lowered, spec.get('aliases', [])) * 4
        playbook_roles = set(spec.get('playbook_roles', []))
        overlap = len(role_set & playbook_roles)
        scores[scenario_name] += overlap
        if overlap == len(role_set) and overlap > 0:
            scores[scenario_name] += 2
        if mode == 'teach' and scenario_name == 'concept_explanation':
            scores[scenario_name] += 4
        if mode == 'drill' and scenario_name == 'mastery_repair':
            scores[scenario_name] += 5
        if mode == 'learn' and scenario_name in {'concept_explanation', 'mastery_repair'}:
            scores[scenario_name] += 3

    if {'ceo', 'investor'} <= role_set:
        scores['strategic_bet'] += 5
    if {'ceo', 'investor', 'analyzer'} <= role_set:
        scores['strategic_bet'] += 3
        scores['stage_gate'] += 2
    if {'pm', 'engineer'} <= role_set:
        scores['mvp_delivery'] += 4
    if {'pm', 'engineer', 'designer'} <= role_set:
        scores['mvp_delivery'] += 3
    if {'teacher', 'analyzer'} <= role_set:
        scores['concept_explanation'] += 2
        scores['mastery_repair'] += 1
    if 'engineer' in role_set and any(token in lowered for token in ['architecture', '架构', 'system design']):
        scores['architecture_review'] += 6
    if any(token in lowered for token in ['rollout', '上线', 'release', '回滚']):
        scores['rollout'] += 6
    if any(token in lowered for token in ['mvp', '最小可行', 'prototype', 'scope']):
        scores['mvp_delivery'] += 6
    if any(token in lowered for token in ['stage-gate', '闸门', 'milestone', '阶段']):
        scores['stage_gate'] += 6
    if any(token in lowered for token in ['进入新市场', 'market entry', 'new market', 'category']):
        scores['market_entry'] += 6
    if any(token in lowered for token in ['portfolio', '重配', '砍', 'cut', 'reallocate']):
        scores['portfolio_reallocation'] += 6
    if any(token in lowered for token in ['research', '样本', '调研', 'experiment', 'evidence']):
        scores['research_validation'] += 4
    if any(token in lowered for token in ['没懂', '还是不会', '误解', '纠偏', 'repair']):
        scores['mastery_repair'] += 6

    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    top_name, top_score = ranked[0]
    if top_score <= 0:
        top_name = 'general'
    return top_name, SCENARIO_LOOKUP[top_name]



def infer_stage(query: str, scenario_spec: dict, explicit_stage: str = '') -> str:
    explicit = explicit_stage.strip().lower()
    stage_aliases = dict(scenario_spec.get('stage_aliases', {}))
    if explicit and explicit in stage_aliases:
        return explicit

    lowered = query.lower()
    ranked: list[tuple[int, str]] = []
    for stage_name, aliases in stage_aliases.items():
        score = text_contains(lowered, aliases) * 3
        if score:
            ranked.append((score, stage_name))
    if not ranked:
        for stage_name, aliases in GENERIC_STAGE_ALIASES.items():
            score = text_contains(lowered, aliases)
            if score:
                ranked.append((score, stage_name))
    if ranked:
        ranked.sort(key=lambda item: (-item[0], item[1]))
        return ranked[0][1]
    return str(scenario_spec.get('default_stage', 'assess'))



def infer_risk_level(query: str, scenario: str, roles: list[str]) -> str:
    lowered = query.lower()
    if scenario in {'strategic_bet', 'market_entry', 'architecture_review', 'rollout'}:
        return 'high'
    if scenario in {'stage_gate', 'portfolio_reallocation', 'mvp_delivery'}:
        return 'medium'
    if any(token in lowered for token in ['生产', 'production', '核心系统', '高风险', '大额投入']):
        return 'high'
    if set(roles) & {'ceo', 'investor', 'engineer'}:
        return 'medium'
    return 'low'



def resolve_role_depth(role: str, mode: str, scenario: str, query: str, needs_stage_gate: bool, needs_execution_gate: bool) -> list[dict]:
    spec = ROLE_LOOKUP.get(role, {})
    files = spec.get('files', {})
    load_rules = spec.get('load_rules', {})
    tokens = list(load_rules.get('mode_map', {}).get(mode, [])) or list(load_rules.get('default', ['controller']))

    design_requested = text_contains(query.lower(), load_rules.get('design_signals', [])) > 0 or needs_stage_gate or needs_execution_gate
    if design_requested and files.get('capabilities', {}).get('design') and 'capabilities.design' not in tokens:
        tokens.append('capabilities.design')
    if scenario in load_rules.get('playbook_scenarios', []) and files.get('playbooks') and 'playbooks' not in tokens:
        tokens.append('playbooks')

    resolved: list[dict] = []
    for token in tokens:
        path = None
        level = token
        if token == 'controller':
            path = spec.get('controller')
        elif token == 'kernel':
            path = files.get('kernel')
        elif token.startswith('capabilities.'):
            cap_name = token.split('.', 1)[1]
            path = files.get('capabilities', {}).get(cap_name)
            level = cap_name
        elif token == 'playbooks':
            path = files.get('playbooks')
        if path:
            resolved.append({'level': level, 'file': path})
    uniq: list[dict] = []
    seen: set[str] = set()
    for item in resolved:
        if item['file'] not in seen:
            seen.add(item['file'])
            uniq.append(item)
    return uniq



def select_examples(
    mode: str,
    style: str,
    roles: list[str],
    scenario: str,
    stage: str,
    output_contracts: list[str],
    frameworks: list[str],
    needs_repair: bool,
    needs_memory: bool,
    needs_stage_gate: bool,
    needs_execution_gate: bool,
    needs_panel: bool,
    enabled: bool,
) -> dict:
    if not enabled:
        return {'enabled': False, 'selected': [], 'manifest_path': str(DEFAULT_MANIFEST), 'reason': 'example disabled by plan'}

    specs = load_manifest(DEFAULT_MANIFEST)
    ranked: list[dict] = []
    for spec in specs:
        score, reasons = score_example(
            spec,
            mode,
            style,
            set(roles),
            scenario,
            stage,
            set(output_contracts),
            set(frameworks),
            needs_repair,
            needs_memory,
            needs_stage_gate,
            needs_execution_gate,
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
    desired = {
        f'scenario:{scenario}' if scenario else '',
        f'stage:{stage}' if stage else '',
        *[f'output:{name}' for name in output_contracts],
    }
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
    desired.discard('')
    if ranked:
        selected.append(ranked[0])
        for candidate in ranked[1:]:
            if should_attach_secondary(selected[0], candidate, desired):
                selected.append(candidate)
                break
    return {'enabled': True, 'selected': selected, 'manifest_path': str(DEFAULT_MANIFEST), 'reason': 'complex plan benefits from example-stabilized output'}



def infer_user_intent(query: str, mode: str, scenario: str) -> str:
    lowered = re.sub(r'\s+', ' ', strip_slash_query(query).strip().lower())
    if mode == 'decision' and scenario == 'strategic_bet':
        return 'should_invest_now'
    if scenario == 'mvp_delivery':
        return 'plan_mvp'
    if scenario == 'architecture_review':
        return 'review_architecture'
    if scenario == 'concept_explanation':
        return 'explain_concept'
    if scenario == 'mastery_repair':
        return 'repair_understanding'
    if len(lowered) <= 80:
        return lowered.replace(' ', '_') or 'general_request'
    return 'general_request'




def has_explicit_slash(query: str) -> bool:
    return bool(re.search(r'/slash\s+', query, flags=re.IGNORECASE))


def infer_entry_route(
    parsed_style,
    scenario: str,
    needs_stage_gate: bool,
    needs_execution_gate: bool,
    needs_memory: bool,
    needs_example: bool,
    workflow: str,
    explicit_slash: bool,
) -> tuple[str, list[str]]:
    reasons: list[str] = []
    if explicit_slash:
        reasons.append('explicit_slash')
    if parsed_style.is_combo:
        reasons.append('combo_contract')
    if parsed_style.is_panel:
        reasons.append('panel_arbitration')
    if scenario and scenario != 'general':
        reasons.append(f'scenario={scenario}')
    if needs_stage_gate:
        reasons.append('stage_gate')
    if needs_execution_gate:
        reasons.append('execution_gate')
    if needs_memory:
        reasons.append('memory_policy')
    if needs_example:
        reasons.append('example_stabilization')
    if workflow in {'role-debate-to-fusion-loop', 'panel-debate-to-fusion-loop', 'memory-writeback-loop'}:
        reasons.append(f'workflow={workflow}')
    if reasons:
        return 'full_control_plane', dedupe_preserve(reasons)
    return 'lightweight', ['simple_single_role']


def build_context_files(mode: str, parsed_style, role_depth: dict[str, list[dict]], combo_resolution, frameworks: list[str], outputs: list[str], example_policy: dict, memory_enabled: bool, workflow: str, entry_route: str, explicit_slash: bool, scenario: str) -> list[dict]:
    workflow_spec = WORKFLOW_LOOKUP.get(workflow, {})
    files: list[dict] = [
        {'path': 'references/system/design-principles.md', 'category': 'system', 'reason': 'global design rules'},
        {'path': 'references/system/response-rules.md', 'category': 'system', 'reason': 'response quality guardrails'},
        {'path': 'references/system/skill-architecture.md', 'category': 'system', 'reason': 'architecture map'},
        {'path': 'references/control-plane/task-schema.md', 'category': 'control-plane', 'reason': 'task object schema'},
        {'path': 'references/control-plane/prompt-assembly-policy.md', 'category': 'control-plane', 'reason': 'prompt assembly policy'},
        {'path': MODE_LOOKUP[mode]['file'], 'category': 'mode', 'reason': f'mode={mode}'},
    ]
    if entry_route == 'full_control_plane':
        files.extend(
            [
                {'path': 'references/control-plane/control-plane-overview.md', 'category': 'control-plane', 'reason': 'control-plane overview'},
                {'path': 'references/control-plane/plan-compiler-rules.md', 'category': 'control-plane', 'reason': 'execution plan compilation logic'},
                {'path': 'references/control-plane/scenario-taxonomy.md', 'category': 'control-plane', 'reason': 'scenario taxonomy'},
                {'path': 'references/control-plane/role-loading-policy.md', 'category': 'control-plane', 'reason': 'role depth loading'},
                {'path': 'references/control-plane/framework-routing.md', 'category': 'control-plane', 'reason': 'framework selection'},
                {'path': 'references/control-plane/output-routing.md', 'category': 'control-plane', 'reason': 'output contract selection'},
                {'path': 'references/control-plane/load-budget-policy.md', 'category': 'control-plane', 'reason': 'context budget policy'},
            ]
        )
    if scenario != 'general' or parsed_style.is_combo or entry_route == 'full_control_plane':
        files.append({'path': 'references/orchestration/routing-rules.md', 'category': 'orchestration', 'reason': 'routing protocol'})
    if explicit_slash or parsed_style.style != 'expert':
        files.append({'path': 'references/orchestration/slash-routing.md', 'category': 'orchestration', 'reason': 'slash protocol'})
    if workflow_spec.get('file'):
        files.append({'path': str(workflow_spec['file']), 'category': 'workflow', 'reason': f'workflow={workflow}'})
    for role in parsed_style.roles:
        for item in role_depth.get(role, []):
            files.append({'path': item['file'], 'category': f'role:{role}', 'reason': f'{role} {item["level"]}'})
    if parsed_style.is_combo:
        combo_entry = COMBO_LOOKUP.get(frozenset(parsed_style.roles))
        if combo_entry:
            files.append({'path': combo_entry['combo_file'], 'category': 'combo', 'reason': 'combo contract'})
        files.append({'path': 'references/orchestration/role-debate-policy.md', 'category': 'orchestration', 'reason': 'debate policy'})
        files.append({'path': 'references/orchestration/fusion-policy.md', 'category': 'orchestration', 'reason': 'fusion policy'})
        if parsed_style.is_panel:
            files.append({'path': 'references/orchestration/panel-routing.md', 'category': 'orchestration', 'reason': 'panel routing'})
    for framework in frameworks:
        framework_spec = FRAMEWORK_LOOKUP.get(framework)
        if framework_spec:
            files.append({'path': framework_spec['file'], 'category': 'framework', 'reason': framework})
    for output_name in outputs:
        output_spec = OUTPUT_LOOKUP.get(output_name)
        if output_spec:
            files.append({'path': output_spec['file'], 'category': 'output', 'reason': output_name})
    if example_policy.get('enabled'):
        files.append({'path': 'references/examples/example-index.md', 'category': 'examples', 'reason': 'example navigation'})
        files.append({'path': 'references/examples/example-selection-policy.md', 'category': 'examples', 'reason': 'few-shot policy'})
        files.append({'path': 'references/examples/example-schema.md', 'category': 'examples', 'reason': 'example pack schema'})
        for item in example_policy.get('selected', []):
            files.append({'path': f'references/examples/{item["file"]}', 'category': 'examples', 'reason': f'example score={item["score"]}'})
    if memory_enabled:
        files.append({'path': 'references/control-plane/memory-injection-policy.md', 'category': 'control-plane', 'reason': 'memory gating'})
        files.append({'path': 'references/memory/knowledge-card-schema.md', 'category': 'memory', 'reason': 'memory schema'})
        files.append({'path': 'references/memory/retrieval-call-policy-v2.md', 'category': 'memory', 'reason': 'retrieval call policy'})
        files.append({'path': 'references/memory/retrieval-assembly.md', 'category': 'memory', 'reason': 'retrieval assembly'})
        files.append({'path': 'references/memory/writeback-gates.md', 'category': 'memory', 'reason': 'writeback gating'})
        files.append({'path': 'references/memory/writeback-policy.md', 'category': 'memory', 'reason': 'writeback policy'})
    deduped: list[dict] = []
    seen: set[str] = set()
    for item in files:
        if item['path'] not in seen:
            seen.add(item['path'])
            deduped.append(item)
    return deduped


def compile_plan(query: str, style: str = '', mode: str = '', scenario: str = '', stage: str = '') -> dict:
    parsed = parse_style(style or extract_from_text(query))
    inferred_mode = infer_mode(query, parsed, mode)
    scenario_name, scenario_spec = infer_scenario(query, parsed.roles, inferred_mode, scenario)
    stage_name = infer_stage(query, scenario_spec, stage)
    risk_level = infer_risk_level(query, scenario_name, parsed.roles)

    combo_resolution = resolve_combo(parsed.style) if parsed.is_combo else None
    scenario_flags = dict(scenario_spec.get('required_flags', {}))
    combo_flags = combo_resolution.required_flags if combo_resolution else {}
    lowered = query.lower()

    needs_stage_gate = bool(scenario_flags.get('stage_gate') or combo_flags.get('stage_gate') or any(token in lowered for token in ['stage-gate', '闸门', 'milestone', 'kill criteria', '止损']))
    needs_execution_gate = bool(scenario_flags.get('execution_gate') or combo_flags.get('execution_gate') or any(token in lowered for token in ['rollout', '上线', '回滚', 'rollback', 'owner', 'observability', '观测']))
    needs_memory = bool(scenario_flags.get('memory') or any(token in lowered for token in ['之前', '上次', '偏好', '记住', 'history', 'memory', '结合我之前']))
    needs_repair = scenario_name == 'mastery_repair' or any(token in lowered for token in ['没懂', '纠偏', '纠错', '还是不会'])
    needs_example = bool(scenario_flags.get('example') or parsed.is_combo or needs_repair or needs_stage_gate or parsed.is_panel)
    explicit_slash = has_explicit_slash(query)

    role_depth = {role: resolve_role_depth(role, inferred_mode, scenario_name, query, needs_stage_gate, needs_execution_gate) for role in parsed.roles}

    mode_spec = MODE_LOOKUP[inferred_mode]
    framework_names = list(mode_spec.get('default_frameworks', [])) + list(scenario_spec.get('default_frameworks', []))
    if combo_resolution:
        framework_names.extend(combo_resolution.frameworks)
    if parsed.is_combo and 'debate-framework' not in framework_names:
        framework_names.append('debate-framework')
    if parsed.is_combo and 'fusion-framework' not in framework_names:
        framework_names.append('fusion-framework')
    if needs_stage_gate:
        framework_names.append('stage-gate-framework')
    if needs_execution_gate:
        framework_names.append('execution-risk-framework')
    framework_names = dedupe_preserve(framework_names)
    framework_positions = {name: idx for idx, name in enumerate(framework_names)}
    framework_names = sorted(framework_names, key=lambda name: (-int(FRAMEWORK_LOOKUP.get(name, {}).get('priority', 0)), framework_positions[name]))

    if combo_resolution:
        output_contracts = list(combo_resolution.output_contracts)
    else:
        output_contracts = list(mode_spec.get('default_outputs', []))
    output_contracts.extend(scenario_spec.get('output_overlays', []))
    if needs_stage_gate and 'stage-gate-output' not in output_contracts:
        output_contracts.append('stage-gate-output')
    output_contracts = dedupe_preserve(output_contracts)

    if combo_resolution and combo_resolution.workflow:
        workflow = combo_resolution.workflow
    elif scenario_spec.get('workflow'):
        workflow = str(scenario_spec['workflow'])
    else:
        workflow = str(mode_spec.get('default_workflow', ''))

    entry_route, escalation_reasons = infer_entry_route(
        parsed,
        scenario_name,
        needs_stage_gate,
        needs_execution_gate,
        needs_memory,
        needs_example,
        workflow,
        explicit_slash,
    )

    example_policy = select_examples(
        inferred_mode,
        parsed.style,
        parsed.roles,
        scenario_name,
        stage_name,
        output_contracts,
        framework_names,
        needs_repair,
        needs_memory,
        needs_stage_gate,
        needs_execution_gate,
        parsed.is_panel,
        enabled=needs_example,
    )
    memory_policy = {
        'enabled': needs_memory,
        'allowed_types': list(mode_spec.get('allowed_memory_types', [])),
        'min_score': int(mode_spec.get('memory_min_score', 5)),
        'gap_limit': int(mode_spec.get('memory_gap', 4)),
        'scenario_match_required': scenario_name != 'general',
        'stage_match_required': needs_stage_gate or scenario_name in {'strategic_bet', 'market_entry', 'portfolio_reallocation', 'mvp_delivery', 'rollout', 'stage_gate'},
        'goal_match_required': parsed.role_count > 1 or parsed.roles[0] not in {'expert', 'teacher'},
        'owner_role_bias': parsed.roles,
    }

    task_object = {
        'query': query,
        'mode': inferred_mode,
        'style': parsed.style,
        'roles': parsed.roles,
        'scenario': scenario_name,
        'stage': stage_name,
        'artifact_type': infer_artifact_type(query),
        'risk_level': risk_level,
        'needs_memory': needs_memory,
        'needs_example': needs_example,
        'needs_stage_gate': needs_stage_gate,
        'needs_execution_gate': needs_execution_gate,
        'primary_output': ' + '.join(output_contracts),
        'user_intent': infer_user_intent(query, inferred_mode, scenario_name),
    }
    workflow_spec = WORKFLOW_LOOKUP.get(workflow, {})
    context_files = build_context_files(
        inferred_mode,
        parsed,
        role_depth,
        combo_resolution,
        framework_names,
        output_contracts,
        example_policy,
        needs_memory,
        workflow,
        entry_route,
        explicit_slash,
        scenario_name,
    )

    combo_payload = None
    if combo_resolution:
        combo_payload = {
            'style': combo_resolution.style,
            'mission': combo_resolution.mission,
            'tensions': combo_resolution.tensions,
            'arbitration_variables': combo_resolution.arbitration_variables,
            'focus_questions': combo_resolution.focus_questions,
            'deliverables': combo_resolution.deliverables,
            'workflow': combo_resolution.workflow,
            'output_contracts': combo_resolution.output_contracts,
            'required_flags': combo_resolution.required_flags,
        }

    return {
        'task': task_object,
        'plan': {
            'entry_route': entry_route,
            'escalation_reasons': escalation_reasons,
            'workflow': workflow,
            'workflow_file': str(workflow_spec.get('file', '')),
            'roles': parsed.roles,
            'role_depth': role_depth,
            'combo_contract': combo_payload,
            'frameworks': framework_names,
            'output_contracts': output_contracts,
            'memory_policy': memory_policy,
            'example_policy': example_policy,
            'context_budget': {'max_examples': 2, 'max_memory_cards': 3, 'max_files_hint': 24 if entry_route == 'full_control_plane' else 12},
            'context_files': context_files,
        },
    }



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('query')
    parser.add_argument('--style', default='')
    parser.add_argument('--mode', default='')
    parser.add_argument('--scenario', default='')
    parser.add_argument('--stage', default='')
    args = parser.parse_args()
    print(json.dumps(compile_plan(args.query, args.style, args.mode, args.scenario, args.stage), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
