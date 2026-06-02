#!/usr/bin/env python3
"""Build structured card drafts for durable insights."""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import asdict, dataclass, field

VALID_TYPES = {
    'source', 'claim', 'model', 'principle', 'heuristic', 'concept',
    'decision', 'misconception', 'drill', 'preference', 'mastery'
}
VALID_ACTIONS = {'create', 'update', 'merge', 'supersede', 'parallel'}
VALID_STATUSES = {'candidate', 'active', 'merged', 'superseded', 'parallel', 'archived'}


@dataclass
class CardDraft:
    action: str
    type: str
    title: str
    card_id: str
    canonical_key: str
    source: str
    summary: str
    evidence: str
    assumptions: str
    boundary: str
    transfer_to: str
    confidence: str
    status: str
    scope: str
    scenario: str = ''
    decision_stage: str = ''
    goal_function: str = ''
    owner_role: str = ''
    kill_criteria: str = ''
    review_cadence: str = ''
    evidence_lineage: list[str] = field(default_factory=list)
    risk_flags: list[str] = field(default_factory=list)
    applicability_score: str = ''
    aliases: list[str] = field(default_factory=list)
    retrieval_triggers: list[str] = field(default_factory=list)
    updated_from: list[str] = field(default_factory=list)
    supersedes: list[str] = field(default_factory=list)
    conflicts_with: list[str] = field(default_factory=list)



def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r'\s+', '-', text)
    text = re.sub(r'[^a-z0-9\-一-鿿]+', '-', text)
    text = re.sub(r'-{2,}', '-', text).strip('-')
    return text or 'untitled'



def split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(',') if item.strip()]



def build(
    card_type: str,
    title: str,
    source: str,
    summary: str,
    action: str,
    scope: str,
    aliases: list[str],
    retrieval_triggers: list[str],
    evidence: str,
    assumptions: str,
    boundary: str,
    transfer_to: str,
    confidence: str,
    status: str,
    updated_from: list[str],
    supersedes: list[str],
    conflicts_with: list[str],
    scenario: str,
    decision_stage: str,
    goal_function: str,
    owner_role: str,
    kill_criteria: str,
    review_cadence: str,
    evidence_lineage: list[str],
    risk_flags: list[str],
    applicability_score: str,
) -> CardDraft:
    normalized_type = card_type.strip().lower()
    if normalized_type not in VALID_TYPES:
        normalized_type = 'claim'
    normalized_action = action.strip().lower()
    if normalized_action not in VALID_ACTIONS:
        normalized_action = 'create'
    normalized_status = status.strip().lower()
    if normalized_status not in VALID_STATUSES:
        normalized_status = 'candidate'

    key_parts = [normalized_type, slugify(title)]
    if scope.strip():
        key_parts.append(slugify(scope))
    if scenario.strip():
        key_parts.append(slugify(scenario))
    canonical_key = ':'.join(key_parts)
    card_id = canonical_key

    if not retrieval_triggers:
        retrieval_triggers = aliases[:2] + [title.strip()]
    if scenario:
        retrieval_triggers.append(scenario)
    if decision_stage:
        retrieval_triggers.append(decision_stage)

    return CardDraft(
        action=normalized_action,
        type=normalized_type,
        title=title.strip(),
        card_id=card_id,
        canonical_key=canonical_key,
        source=source.strip() or 'conversation',
        summary=summary.strip(),
        evidence=evidence.strip() or 'source-supported points or user-confirmed signals',
        assumptions=assumptions.strip() or 'fill only if the claim depends on unstated premises',
        boundary=boundary.strip() or 'where this card should not be over-applied',
        transfer_to=transfer_to.strip() or 'adjacent scenarios where this insight may reuse',
        confidence=confidence.strip() or 'high / medium / low',
        status=normalized_status,
        scope=scope.strip(),
        scenario=scenario.strip(),
        decision_stage=decision_stage.strip(),
        goal_function=goal_function.strip(),
        owner_role=owner_role.strip(),
        kill_criteria=kill_criteria.strip(),
        review_cadence=review_cadence.strip(),
        evidence_lineage=evidence_lineage,
        risk_flags=risk_flags,
        applicability_score=applicability_score.strip(),
        aliases=aliases,
        retrieval_triggers=list(dict.fromkeys(retrieval_triggers)),
        updated_from=updated_from,
        supersedes=supersedes,
        conflicts_with=conflicts_with,
    )



def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('card_type')
    parser.add_argument('title')
    parser.add_argument('summary')
    parser.add_argument('--action', default='create')
    parser.add_argument('--source', default='conversation')
    parser.add_argument('--scope', default='')
    parser.add_argument('--aliases', default='')
    parser.add_argument('--retrieval-triggers', default='')
    parser.add_argument('--evidence', default='')
    parser.add_argument('--assumptions', default='')
    parser.add_argument('--boundary', default='')
    parser.add_argument('--transfer-to', default='')
    parser.add_argument('--confidence', default='high / medium / low')
    parser.add_argument('--status', default='candidate')
    parser.add_argument('--updated-from', default='')
    parser.add_argument('--supersedes', default='')
    parser.add_argument('--conflicts-with', default='')
    parser.add_argument('--scenario', default='')
    parser.add_argument('--decision-stage', default='')
    parser.add_argument('--goal-function', default='')
    parser.add_argument('--owner-role', default='')
    parser.add_argument('--kill-criteria', default='')
    parser.add_argument('--review-cadence', default='')
    parser.add_argument('--evidence-lineage', default='')
    parser.add_argument('--risk-flags', default='')
    parser.add_argument('--applicability-score', default='')
    args = parser.parse_args()

    card = build(
        args.card_type,
        args.title,
        args.source,
        args.summary,
        args.action,
        args.scope,
        split_csv(args.aliases),
        split_csv(args.retrieval_triggers),
        args.evidence,
        args.assumptions,
        args.boundary,
        args.transfer_to,
        args.confidence,
        args.status,
        split_csv(args.updated_from),
        split_csv(args.supersedes),
        split_csv(args.conflicts_with),
        args.scenario,
        args.decision_stage,
        args.goal_function,
        args.owner_role,
        args.kill_criteria,
        args.review_cadence,
        split_csv(args.evidence_lineage),
        split_csv(args.risk_flags),
        args.applicability_score,
    )
    print(json.dumps(asdict(card), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
