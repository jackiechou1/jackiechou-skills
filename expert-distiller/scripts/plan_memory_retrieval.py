#!/usr/bin/env python3
"""Rank memory cards and select a small retrieval set for the current query."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from skill_manifest import mode_lookup, role_lookup


MODE_LOOKUP = mode_lookup()
ROLE_LOOKUP = role_lookup()
CONFIDENCE_RANK = {'low': 1, 'medium': 2, 'high': 3}
STATUS_PENALTY = {'active': 0, 'parallel': 1, 'candidate': 2, 'merged': 3, 'superseded': 5, 'archived': 6}
EN_STOPWORDS = {
    'the', 'a', 'an', 'and', 'or', 'to', 'of', 'for', 'in', 'on', 'at', 'by', 'with', 'is', 'are', 'be',
    'this', 'that', 'it', 'as', 'from', 'into', 'your', 'our', 'their', 'my', 'we', 'you', 'they', 'me'
}



def tokenize(text: str) -> list[str]:
    normalized = text.lower().replace('_', ' ')
    normalized = re.sub(r'[^0-9a-z\u4e00-\u9fff]+', ' ', normalized)
    normalized = re.sub(r'\s+', ' ', normalized).strip()
    tokens: list[str] = []
    for match in re.finditer(r'[a-z0-9]+|[\u4e00-\u9fff]+', normalized):
        piece = match.group(0)
        if re.fullmatch(r'[a-z0-9]+', piece):
            if piece not in EN_STOPWORDS and len(piece) > 1:
                tokens.append(piece)
        else:
            if len(piece) == 1:
                tokens.append(piece)
            else:
                tokens.append(piece)
                tokens.extend(piece[i:i + 2] for i in range(len(piece) - 1))
    return tokens



def load_cards(path: str) -> list[dict]:
    raw = Path(path).read_text(encoding='utf-8').strip()
    if not raw:
        return []
    try:
        data = json.loads(raw)
        if isinstance(data, list):
            return data
        if isinstance(data, dict):
            return [data]
    except json.JSONDecodeError:
        pass
    cards: list[dict] = []
    for line in raw.splitlines():
        line = line.strip()
        if line:
            cards.append(json.loads(line))
    return cards



def confidence_value(card: dict) -> int:
    text = str(card.get('confidence', '')).lower()
    for key, value in CONFIDENCE_RANK.items():
        if key in text:
            return value
    return 0



def infer_mode_from_query(query: str) -> str:
    lowered = query.lower()
    scores = {mode: 0 for mode in MODE_LOOKUP}
    for mode_name, spec in MODE_LOOKUP.items():
        for alias in spec.get('aliases', []):
            if str(alias).lower() in lowered:
                scores[mode_name] += 3
    if any(token in lowered for token in ['该不该', '是否', '决策', '下注', '选择', '方案', 'should', 'choose']):
        scores['decision'] += 5
    if any(token in lowered for token in ['考考我', '纠错', '迁移题', 'drill', 'quiz']):
        scores['drill'] += 5
    if any(token in lowered for token in ['讲', '解释', '理解', '为什么', 'teach', 'explain']):
        scores['teach'] += 4
    if any(token in lowered for token in ['学习', '掌握', '学会', 'learn']):
        scores['learn'] += 4
    if any(token in lowered for token in ['综合', '汇总', 'synthesize']):
        scores['synthesize'] += 4
    if any(token in lowered for token in ['分析', 'analyze']):
        scores['analyze'] += 4
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    return ranked[0][0] if ranked[0][1] > 0 else 'distill'



def mode_spec(mode: str) -> dict:
    return MODE_LOOKUP.get(mode, MODE_LOOKUP['distill'])



def mode_allowed_types(mode: str) -> set[str]:
    return set(mode_spec(mode).get('allowed_memory_types', []))



def mode_min_score(mode: str) -> int:
    return int(mode_spec(mode).get('memory_min_score', 5))



def mode_gap(mode: str) -> int:
    return int(mode_spec(mode).get('memory_gap', 4))



def mode_type_bonus(mode: str, card_type: str) -> int:
    allowed = mode_allowed_types(mode)
    if card_type not in allowed:
        return -4
    if mode in {'teach', 'learn', 'drill'} and card_type in {'mastery', 'misconception', 'concept'}:
        return 3
    if mode in {'decision', 'synthesize'} and card_type in {'decision', 'model', 'principle'}:
        return 3
    if mode in {'distill', 'analyze'} and card_type in {'model', 'principle', 'concept'}:
        return 2
    if card_type == 'preference':
        return 1
    return 0



def role_goal_tokens(roles: list[str]) -> set[str]:
    tokens: set[str] = set()
    for role in roles:
        goal = str(ROLE_LOOKUP.get(role, {}).get('goal_function', ''))
        tokens.update(tokenize(goal))
    return tokens



def score_card(query_tokens: list[str], card: dict, mode: str, scenario: str, stage: str, roles: list[str], goal_tokens: set[str]) -> tuple[int, dict]:
    fields = {
        'title': str(card.get('title', '')),
        'summary': str(card.get('summary', '')),
        'scope': str(card.get('scope', '')),
        'aliases': ' '.join(str(item) for item in card.get('aliases', [])),
        'retrieval_triggers': ' '.join(str(item) for item in card.get('retrieval_triggers', [])),
        'scenario': str(card.get('scenario', '')),
        'decision_stage': str(card.get('decision_stage', '')),
        'goal_function': str(card.get('goal_function', '')),
        'owner_role': str(card.get('owner_role', '')),
    }
    field_tokens = {name: set(tokenize(value)) for name, value in fields.items()}
    query_set = set(query_tokens)
    overlap = sum(len(query_set & token_set) for token_set in field_tokens.values())
    title_hit = len(query_set & field_tokens['title'])
    trigger_hit = len(query_set & field_tokens['retrieval_triggers'])
    scope_hit = len(query_set & field_tokens['scope'])
    scenario_hit = 1 if scenario and str(card.get('scenario', '')).lower() == scenario.lower() else 0
    stage_hit = 1 if stage and str(card.get('decision_stage', '')).lower() == stage.lower() else 0
    owner_hit = 1 if roles and str(card.get('owner_role', '')).lower() in {role.lower() for role in roles} else 0
    goal_hit = len(goal_tokens & field_tokens['goal_function'])
    card_type = str(card.get('type', '')).lower()
    confidence = confidence_value(card)
    status = str(card.get('status', 'active')).lower()
    type_bonus = mode_type_bonus(mode, card_type)
    scenario_bonus = 0
    if scenario:
        if scenario_hit:
            scenario_bonus = 4
        elif card.get('scenario'):
            scenario_bonus = -2
    stage_bonus = 0
    if stage:
        if stage_hit:
            stage_bonus = 3
        elif card.get('decision_stage'):
            stage_bonus = -1
    owner_bonus = owner_hit * 2
    goal_bonus = min(goal_hit, 3)
    score = (
        overlap * 2
        + title_hit * 3
        + trigger_hit * 2
        + scope_hit
        + type_bonus
        + confidence
        - STATUS_PENALTY.get(status, 2)
        + scenario_bonus
        + stage_bonus
        + owner_bonus
        + goal_bonus
    )
    explanation = {
        'card_id': card.get('card_id') or card.get('canonical_key') or card.get('title'),
        'title': card.get('title'),
        'type': card_type,
        'status': status,
        'score': score,
        'overlap': overlap,
        'title_hit': title_hit,
        'trigger_hit': trigger_hit,
        'scope_hit': scope_hit,
        'scenario_hit': scenario_hit,
        'stage_hit': stage_hit,
        'owner_hit': owner_hit,
        'goal_hit': goal_hit,
        'signal_strength': overlap + title_hit + trigger_hit + scope_hit + scenario_hit + stage_hit + owner_hit + goal_hit,
        'confidence_bonus': confidence,
        'type_bonus': type_bonus,
        'scenario_bonus': scenario_bonus,
        'stage_bonus': stage_bonus,
        'owner_bonus': owner_bonus,
        'goal_bonus': goal_bonus,
    }
    return score, explanation



def plan_retrieval(
    query: str,
    cards_file: str,
    mode: str = '',
    limit: int = 3,
    scenario: str = '',
    stage: str = '',
    roles: list[str] | None = None,
    require_scenario_match: bool = False,
    require_stage_match: bool = False,
    goal_match_required: bool = False,
) -> dict:
    cards = load_cards(cards_file)
    normalized_mode = mode.strip().lower() or infer_mode_from_query(query)
    roles = roles or []
    goal_tokens = role_goal_tokens(roles)
    query_tokens = tokenize(query)
    ranked: list[tuple[int, dict, dict]] = []
    for card in cards:
        score, explanation = score_card(query_tokens, card, normalized_mode, scenario, stage, roles, goal_tokens)
        ranked.append((score, explanation, card))

    ranked.sort(key=lambda item: (-item[0], str(item[1]['card_id'])))
    min_score = mode_min_score(normalized_mode)
    gap_limit = mode_gap(normalized_mode)
    selected: list[dict] = []
    top_score = ranked[0][0] if ranked else 0
    relative_floor = max(min_score, int(top_score * 0.22)) if top_score > 0 else min_score
    allowed_types = sorted(mode_allowed_types(normalized_mode))

    for score, explanation, card in ranked:
        if score < min_score:
            continue
        if explanation['signal_strength'] <= 0:
            continue
        if selected and score < relative_floor:
            continue
        card_type = str(card.get('type', '')).lower()
        if card_type not in mode_allowed_types(normalized_mode):
            continue
        if require_scenario_match and scenario and card.get('scenario') and explanation['scenario_hit'] == 0:
            continue
        if require_stage_match and stage and card.get('decision_stage') and explanation['stage_hit'] == 0:
            continue
        if goal_match_required and roles and card.get('goal_function') and explanation['goal_hit'] == 0:
            continue
        selected.append({'card': card, 'score_detail': explanation})
        if len(selected) >= max(limit, 1):
            break

    result = {
        'query': query,
        'mode': normalized_mode,
        'scenario': scenario or None,
        'stage': stage or None,
        'roles': roles,
        'selected_count': len(selected),
        'allowed_types': allowed_types,
        'min_score': min_score,
        'gap_limit': gap_limit,
        'relative_floor': relative_floor,
        'selected': selected,
        'guidance': '优先注入同 mode、同场景、同阶段、且与当前角色目标函数兼容的卡；低于最低分、没有信号、或与第一名差距过大的卡直接截断。',
    }
    return result



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('query')
    parser.add_argument('cards_file')
    parser.add_argument('--mode', default='')
    parser.add_argument('--limit', type=int, default=3)
    parser.add_argument('--scenario', default='')
    parser.add_argument('--stage', default='')
    parser.add_argument('--roles', default='')
    parser.add_argument('--require-scenario-match', action='store_true')
    parser.add_argument('--require-stage-match', action='store_true')
    parser.add_argument('--goal-match-required', action='store_true')
    args = parser.parse_args()

    roles = [item.strip() for item in args.roles.split(',') if item.strip()]
    result = plan_retrieval(
        args.query,
        args.cards_file,
        mode=args.mode,
        limit=args.limit,
        scenario=args.scenario,
        stage=args.stage,
        roles=roles,
        require_scenario_match=args.require_scenario_match,
        require_stage_match=args.require_stage_match,
        goal_match_required=args.goal_match_required,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
