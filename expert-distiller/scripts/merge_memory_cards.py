#!/usr/bin/env python3
"""Compare and merge two memory cards with scope-aware conflict handling."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

CONFIDENCE_RANK = {'low': 1, 'medium': 2, 'high': 3}
NEGATIONS = ('不', '不是', '不会', '不要', 'not ', "isn't", "doesn't", 'never', 'no ', 'avoid', 'without')
REFINEMENT_PATTERNS = ('不是', '而是', 'not only', 'rather than', '更准确', '更具体', '准确地说')
EN_STOPWORDS = {
    'the', 'a', 'an', 'and', 'or', 'to', 'of', 'for', 'in', 'on', 'at', 'by', 'with', 'is', 'are', 'be',
    'this', 'that', 'it', 'as', 'from', 'into', 'your', 'our', 'their', 'my', 'we', 'you', 'they'
}
TYPE_THRESHOLDS = {
    'preference': 0.20,
    'mastery': 0.20,
    'misconception': 0.22,
    'concept': 0.24,
    'principle': 0.24,
    'heuristic': 0.24,
    'model': 0.24,
    'drill': 0.26,
    'decision': 0.30,
    'claim': 0.32,
    'source': 0.40,
}


def load_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding='utf-8'))


def confidence_value(card: dict) -> int:
    text = str(card.get('confidence', '')).strip().lower()
    for key, value in CONFIDENCE_RANK.items():
        if key in text:
            return value
    return 0




def canonical_stem(card: dict) -> str:
    key = str(card.get('canonical_key', '')).strip().lower()
    if not key:
        return ''
    parts = [part for part in key.split(':') if part]
    if len(parts) >= 3:
        return ':'.join(parts[:-1])
    return key

def alias_set(card: dict) -> set[str]:
    values = {str(item).strip().lower() for item in card.get('aliases', []) if str(item).strip()}
    title = str(card.get('title', '')).strip().lower()
    if title:
        values.add(title)
    return values


def unique_preserving_order(values: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        cleaned = str(value).strip()
        key = cleaned.lower()
        if cleaned and key not in seen:
            seen.add(key)
            result.append(cleaned)
    return result


def normalize_text(text: str) -> str:
    lowered = text.lower().replace('_', ' ')
    lowered = re.sub(r'[^0-9a-z\u4e00-\u9fff]+', ' ', lowered)
    return re.sub(r'\s+', ' ', lowered).strip()


def tokenize(text: str) -> list[str]:
    normalized = normalize_text(text)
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


def token_set(text: str) -> set[str]:
    return set(tokenize(text))


def jaccard(left: set[str], right: set[str]) -> float:
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)


def card_type(card: dict) -> str:
    return str(card.get('type', '')).strip().lower()


def card_signature(card: dict) -> str:
    parts = [
        str(card.get('title', '')),
        str(card.get('summary', '')),
        str(card.get('scope', '')),
        ' '.join(str(item) for item in card.get('aliases', [])),
        ' '.join(str(item) for item in card.get('retrieval_triggers', [])),
    ]
    return ' '.join(part for part in parts if part).strip()


def scope_relation(base: dict, incoming: dict) -> tuple[str, float]:
    left_scope = str(base.get('scope', '')).strip()
    right_scope = str(incoming.get('scope', '')).strip()
    if not left_scope or not right_scope:
        return 'same_or_missing', 1.0 if left_scope == right_scope else 0.75
    left_norm = normalize_text(left_scope)
    right_norm = normalize_text(right_scope)
    if left_norm == right_norm:
        return 'same', 1.0
    similarity = jaccard(token_set(left_scope), token_set(right_scope))
    if similarity >= 0.35:
        return 'related', similarity
    return 'different', similarity


def lexical_match(base: dict, incoming: dict) -> bool:
    base_aliases = alias_set(base)
    incoming_aliases = alias_set(incoming)
    return bool(base_aliases & incoming_aliases)


def semantic_similarity(base: dict, incoming: dict) -> float:
    left_core = token_set(' '.join([str(base.get('title', '')), str(base.get('scope', '')), ' '.join(str(x) for x in base.get('aliases', []))]))
    right_core = token_set(' '.join([str(incoming.get('title', '')), str(incoming.get('scope', '')), ' '.join(str(x) for x in incoming.get('aliases', []))]))
    left_full = token_set(card_signature(base))
    right_full = token_set(card_signature(incoming))
    return round(jaccard(left_core, right_core) * 0.65 + jaccard(left_full, right_full) * 0.35, 3)


def threshold_for(card: dict) -> float:
    return TYPE_THRESHOLDS.get(card_type(card), 0.32)


def looks_like_refinement(text: str) -> bool:
    lowered = text.lower()
    return ('不是' in lowered and '而是' in lowered) or any(token in lowered for token in REFINEMENT_PATTERNS[2:])


def is_refinement_pair(base: dict, incoming: dict, similarity: float) -> bool:
    if similarity < max(0.16, threshold_for(base) - 0.05):
        return False
    base_text = ' '.join([str(base.get('title', '')), str(base.get('summary', ''))])
    incoming_text = ' '.join([str(incoming.get('title', '')), str(incoming.get('summary', ''))])
    return looks_like_refinement(base_text) or looks_like_refinement(incoming_text)


def has_negation(text: str) -> bool:
    lowered = text.lower()
    return any(token in lowered for token in NEGATIONS)


def detect_conflict(base: dict, incoming: dict, similarity: float) -> bool:
    if similarity < 0.12:
        return False
    if is_refinement_pair(base, incoming, similarity):
        return False
    base_text = ' '.join([str(base.get('title', '')), str(base.get('summary', ''))]).strip()
    incoming_text = ' '.join([str(incoming.get('title', '')), str(incoming.get('summary', ''))]).strip()
    if not base_text or not incoming_text:
        return False
    if has_negation(base_text) != has_negation(incoming_text):
        return True
    exclusives = ('必须', '只能', 'only', 'must', 'always', 'never')
    left_exclusive = any(token in base_text.lower() for token in exclusives)
    right_exclusive = any(token in incoming_text.lower() for token in exclusives)
    if left_exclusive and right_exclusive and similarity >= 0.22 and normalize_text(base_text) != normalize_text(incoming_text):
        return True
    return False


def match_strength(base: dict, incoming: dict, similarity: float, scope_status: str) -> tuple[str, list[str]]:
    reasons: list[str] = []
    if base.get('canonical_key') and base.get('canonical_key') == incoming.get('canonical_key'):
        reasons.append('canonical_key match')
        return 'high', reasons
    if card_type(base) != card_type(incoming):
        reasons.append('type mismatch')
        return 'low', reasons
    if canonical_stem(base) and canonical_stem(base) == canonical_stem(incoming):
        reasons.append('canonical stem match')
        if scope_status in {'different', 'related'}:
            return 'medium', reasons
        return 'high', reasons
    if lexical_match(base, incoming):
        reasons.append('title/alias overlap')
        return 'high', reasons
    threshold = threshold_for(base)
    reasons.append(f'semantic={similarity:.3f}')
    reasons.append(f'scope={scope_status}')
    if similarity >= threshold + 0.12:
        return 'high', reasons
    if similarity >= threshold:
        return 'medium', reasons
    if scope_status == 'same_or_missing' and similarity >= max(0.16, threshold - 0.06):
        reasons.append('compatible under same_or_missing scope')
        return 'medium', reasons
    return 'low', reasons


def choose_primary(base: dict, incoming: dict, similarity: float) -> tuple[dict, dict]:
    base_conf = confidence_value(base)
    incoming_conf = confidence_value(incoming)
    if incoming_conf > base_conf:
        return incoming, base
    if base_conf > incoming_conf:
        return base, incoming
    if is_refinement_pair(base, incoming, similarity):
        base_summary = len(str(base.get('summary', '')).strip())
        incoming_summary = len(str(incoming.get('summary', '')).strip())
        if incoming_summary > base_summary:
            return incoming, base
    base_specificity = len(token_set(card_signature(base)))
    incoming_specificity = len(token_set(card_signature(incoming)))
    if incoming_specificity > base_specificity:
        return incoming, base
    return base, incoming


def merge_text(primary: dict, secondary: dict, field: str) -> str:
    values = unique_preserving_order([str(primary.get(field, '')).strip(), str(secondary.get(field, '')).strip()])
    return ' | '.join(values)


def merge_cards(base: dict, incoming: dict) -> dict:
    similarity = semantic_similarity(base, incoming)
    scope_status, scope_similarity = scope_relation(base, incoming)
    strength, reasons = match_strength(base, incoming, similarity, scope_status)
    conflict = detect_conflict(base, incoming, similarity)

    reasoning = reasons + [f'scope_similarity={scope_similarity:.3f}']
    if strength == 'low':
        return {
            'decision': 'keep-separate',
            'reasoning': reasoning + ['match strength too low'],
            'merged_card': None,
        }

    if conflict and scope_status in {'different', 'related'}:
        merged = dict(incoming)
        merged['status'] = 'parallel'
        merged['action'] = 'parallel'
        merged['conflicts_with'] = unique_preserving_order(
            list(incoming.get('conflicts_with', []))
            + [str(base.get('card_id') or base.get('canonical_key') or base.get('title'))]
        )
        return {
            'decision': 'parallel',
            'reasoning': reasoning + ['conflict appears to come from scope shift or stage difference'],
            'merged_card': merged,
        }

    primary, secondary = choose_primary(base, incoming, similarity)
    merged = dict(primary)
    merged['aliases'] = unique_preserving_order(
        list(primary.get('aliases', []))
        + list(secondary.get('aliases', []))
        + [str(secondary.get('title', ''))]
    )
    merged['retrieval_triggers'] = unique_preserving_order(
        list(primary.get('retrieval_triggers', [])) + list(secondary.get('retrieval_triggers', []))
    )
    merged['updated_from'] = unique_preserving_order(
        list(primary.get('updated_from', []))
        + [str(base.get('card_id') or base.get('canonical_key') or base.get('title'))]
        + [str(incoming.get('card_id') or incoming.get('canonical_key') or incoming.get('title'))]
    )
    merged['source'] = merge_text(primary, secondary, 'source')
    merged['evidence'] = merge_text(primary, secondary, 'evidence')
    merged['assumptions'] = merge_text(primary, secondary, 'assumptions')
    merged['boundary'] = merge_text(primary, secondary, 'boundary')
    merged['transfer_to'] = merge_text(primary, secondary, 'transfer_to')
    merged['scope'] = str(primary.get('scope') or secondary.get('scope') or '')
    merged['summary'] = str(primary.get('summary') or secondary.get('summary') or '')
    merged['status'] = 'active'

    if conflict:
        merged['conflicts_with'] = unique_preserving_order(
            list(primary.get('conflicts_with', []))
            + [str(secondary.get('card_id') or secondary.get('canonical_key') or secondary.get('title'))]
        )
        merged['supersedes'] = unique_preserving_order(
            list(primary.get('supersedes', []))
            + [str(secondary.get('card_id') or secondary.get('canonical_key') or secondary.get('title'))]
        )
        merged['action'] = 'supersede'
        decision = 'supersede'
        reasoning = reasoning + ['same-scope conflict; higher-confidence or more specific card kept as primary']
    else:
        merged['action'] = 'merge'
        decision = 'merge'
        if is_refinement_pair(base, incoming, similarity):
            reasoning = reasoning + ['compatible refinement detected; cards consolidated']
        else:
            reasoning = reasoning + ['cards are compatible and consolidated']

    return {
        'decision': decision,
        'reasoning': reasoning,
        'merged_card': merged,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('base')
    parser.add_argument('incoming')
    args = parser.parse_args()
    base = load_json(args.base)
    incoming = load_json(args.incoming)
    print(json.dumps(merge_cards(base, incoming), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
