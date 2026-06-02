#!/usr/bin/env python3
from __future__ import annotations

import re
from collections import Counter
from typing import Any

from scripts.shared._common import normalize_text


DEFAULT_KEYWORD_DERIVATION: dict[str, Any] = {
    "first_round_search_limit": 6,
    "title_refinement_enabled": True,
    "title_refinement_limit": 6,
    "title_refinement_min_occurrences": 2,
    "title_refinement_min_length": 2,
    "title_refinement_max_length": 16,
    "stopwords": [
        "推荐",
        "攻略",
        "避坑",
        "测评",
        "对比",
        "需求",
        "经验",
        "项目",
        "兼职",
        "开箱",
        "口碑",
        "资料",
        "规划",
        "时间安排",
        "预算",
        "方案",
        "风格",
        "使用顺序",
        "成分",
        "哪个好用",
        "值不值得买",
        "怎么选",
        "怎么做",
        "怎么找",
        "怎么学",
        "怎么准备",
        "怎么吃",
        "怎么装",
        "怎么用",
        "怎么坚持",
        "怎么避坑",
        "有什么",
        "如何开始",
        "新手",
        "上班族",
        "需要注意什么",
        "适合什么肤质",
        "需要报班吗",
        "资料怎么找",
        "要注意什么",
    ],
    "families": {
        "money": {
            "match_any": ["副业", "兼职", "赚钱", "变现", "创业", "项目", "开店", "接单", "摆摊"],
            "prefix_templates": [
                "有什么{topic}推荐",
                "怎么找{topic}",
                "怎么做{topic}",
                "如何开始{topic}",
                "新手怎么做{topic}",
                "上班族怎么做{topic}",
            ],
            "suffix_templates": ["推荐", "攻略", "需求", "避坑", "项目", "兼职"],
        },
        "product": {
            "match_any": ["产品", "工具", "软件", "app", "平台", "系统", "插件", "品牌", "耳机", "手机", "电脑"],
            "prefix_templates": [
                "有什么{topic}推荐",
                "{topic}怎么选",
                "{topic}哪个好用",
                "{topic}值得买吗",
                "新手怎么选{topic}",
                "{topic}怎么避坑",
            ],
            "suffix_templates": ["推荐", "测评", "对比", "避坑", "口碑", "开箱"],
        },
        "beauty": {
            "match_any": ["护肤", "美妆", "化妆", "面膜", "精华", "粉底", "口红", "防晒", "祛痘", "洗发"],
            "prefix_templates": [
                "有什么{topic}推荐",
                "{topic}怎么选",
                "{topic}怎么用",
                "新手怎么开始{topic}",
                "{topic}适合什么肤质",
                "{topic}怎么避坑",
            ],
            "suffix_templates": ["推荐", "攻略", "测评", "避坑", "使用顺序", "成分"],
        },
        "study": {
            "match_any": ["考研", "考公", "考编", "学习", "备考", "英语", "雅思", "课程", "刷题", "论文"],
            "prefix_templates": [
                "怎么开始{topic}",
                "{topic}怎么准备",
                "{topic}怎么学",
                "{topic}需要报班吗",
                "新手怎么准备{topic}",
                "{topic}资料怎么找",
            ],
            "suffix_templates": ["攻略", "经验", "资料", "规划", "时间安排", "避坑"],
        },
        "health": {
            "match_any": ["减肥", "健身", "跑步", "瘦身", "养生", "饮食", "睡眠", "体脂"],
            "prefix_templates": [
                "怎么开始{topic}",
                "{topic}怎么坚持",
                "{topic}怎么吃",
                "{topic}需要注意什么",
                "新手怎么做{topic}",
                "{topic}怎么避坑",
            ],
            "suffix_templates": ["攻略", "计划", "食谱", "经验", "避坑", "打卡"],
        },
        "home": {
            "match_any": ["装修", "家装", "租房", "家具", "家电", "收纳", "卧室", "客厅", "通勤"],
            "prefix_templates": [
                "有什么{topic}推荐",
                "{topic}怎么选",
                "{topic}怎么装",
                "{topic}要注意什么",
                "新手怎么做{topic}",
                "{topic}怎么避坑",
            ],
            "suffix_templates": ["攻略", "清单", "避坑", "预算", "方案", "风格"],
        },
        "generic": {
            "match_any": [],
            "prefix_templates": [
                "有什么{topic}推荐",
                "{topic}怎么选",
                "{topic}怎么做",
                "如何开始{topic}",
                "新手怎么入门{topic}",
                "{topic}要注意什么",
            ],
            "suffix_templates": ["推荐", "攻略", "需求", "避坑", "项目", "经验"],
        },
    },
}

EXPANDED_KEYWORD_DERIVATION_DEFAULTS: dict[str, Any] = {
    "families": {
        "pet": {
            "match_any": ["\u5ba0\u7269", "\u732b", "\u72d7", "\u517b\u732b", "\u517b\u72d7", "\u732b\u7cae", "\u72d7\u7cae", "\u732b\u7802", "\u5ba0\u7269\u533b\u9662"],
            "prefix_templates": [
                "\u6709\u4ec0\u4e48{topic}\u63a8\u8350",
                "{topic}\u600e\u4e48\u9009",
                "\u65b0\u624b\u600e\u4e48\u517b{topic}",
                "{topic}\u9700\u8981\u51c6\u5907\u4ec0\u4e48",
                "{topic}\u8981\u6ce8\u610f\u4ec0\u4e48",
                "{topic}\u600e\u4e48\u907f\u5751",
            ],
            "suffix_templates": ["\u63a8\u8350", "\u653b\u7565", "\u6e05\u5355", "\u907f\u5751", "\u5582\u517b", "\u7ecf\u9a8c"],
        },
        "auto": {
            "match_any": ["\u6c7d\u8f66", "\u4e70\u8f66", "\u7528\u8f66", "\u65b0\u80fd\u6e90", "\u7535\u8f66", "\u6cb9\u8f66", "suv", "\u8f66\u9669"],
            "prefix_templates": [
                "\u6709\u4ec0\u4e48{topic}\u63a8\u8350",
                "{topic}\u600e\u4e48\u9009",
                "{topic}\u503c\u5f97\u4e70\u5417",
                "\u65b0\u624b\u600e\u4e48\u4e70{topic}",
                "{topic}\u8981\u6ce8\u610f\u4ec0\u4e48",
                "{topic}\u600e\u4e48\u907f\u5751",
            ],
            "suffix_templates": ["\u63a8\u8350", "\u653b\u7565", "\u5bf9\u6bd4", "\u907f\u5751", "\u843d\u5730", "\u7ecf\u9a8c"],
        },
        "maternal": {
            "match_any": ["\u6bcd\u5a74", "\u5b9d\u5b9d", "\u5a74\u513f", "\u5b55\u671f", "\u5976\u7c89", "\u8f85\u98df", "\u5c3f\u4e0d\u6e7f", "\u65e9\u6559"],
            "prefix_templates": [
                "\u6709\u4ec0\u4e48{topic}\u63a8\u8350",
                "{topic}\u600e\u4e48\u9009",
                "\u65b0\u624b\u600e\u4e48\u51c6\u5907{topic}",
                "{topic}\u4ec0\u4e48\u65f6\u5019\u5f00\u59cb",
                "{topic}\u8981\u6ce8\u610f\u4ec0\u4e48",
                "{topic}\u600e\u4e48\u907f\u5751",
            ],
            "suffix_templates": ["\u63a8\u8350", "\u653b\u7565", "\u6e05\u5355", "\u907f\u5751", "\u7ecf\u9a8c", "\u51c6\u5907"],
        },
        "travel": {
            "match_any": ["\u65c5\u6e38", "\u51fa\u884c", "\u81ea\u7531\u884c", "\u673a\u7968", "\u9152\u5e97", "\u7b7e\u8bc1", "\u81ea\u9a7e", "\u6e38\u73a9"],
            "prefix_templates": [
                "\u6709\u4ec0\u4e48{topic}\u63a8\u8350",
                "{topic}\u600e\u4e48\u5b89\u6392",
                "{topic}\u9700\u8981\u51c6\u5907\u4ec0\u4e48",
                "\u65b0\u624b\u600e\u4e48\u505a{topic}",
                "{topic}\u8981\u6ce8\u610f\u4ec0\u4e48",
                "{topic}\u600e\u4e48\u907f\u5751",
            ],
            "suffix_templates": ["\u653b\u7565", "\u6e05\u5355", "\u8def\u7ebf", "\u907f\u5751", "\u4f53\u9a8c", "\u9884\u7b97"],
        },
        "emotion": {
            "match_any": ["\u60c5\u611f", "\u604b\u7231", "\u5206\u624b", "\u590d\u5408", "\u76f8\u4eb2", "\u5a5a\u59fb", "\u8131\u5355", "\u4f34\u4fa3"],
            "prefix_templates": [
                "\u600e\u4e48\u5f00\u59cb{topic}",
                "{topic}\u600e\u4e48\u5904\u7406",
                "{topic}\u600e\u4e48\u89e3\u51b3",
                "{topic}\u9700\u8981\u6ce8\u610f\u4ec0\u4e48",
                "\u65b0\u624b\u600e\u4e48\u770b{topic}",
                "{topic}\u600e\u4e48\u907f\u5751",
            ],
            "suffix_templates": ["\u653b\u7565", "\u7ecf\u9a8c", "\u5efa\u8bae", "\u907f\u5751", "\u95ee\u9898", "\u590d\u76d8"],
        },
        "career": {
            "match_any": ["\u804c\u573a", "\u9762\u8bd5", "\u7b80\u5386", "\u6c42\u804c", "\u8df3\u69fd", "\u8f6c\u884c", "\u5b9e\u4e60", "offer", "\u4e0a\u73ed"],
            "prefix_templates": [
                "\u600e\u4e48\u51c6\u5907{topic}",
                "{topic}\u600e\u4e48\u505a",
                "{topic}\u600e\u4e48\u63d0\u5347",
                "\u65b0\u624b\u600e\u4e48\u5165\u884c{topic}",
                "{topic}\u8981\u6ce8\u610f\u4ec0\u4e48",
                "{topic}\u600e\u4e48\u907f\u5751",
            ],
            "suffix_templates": ["\u653b\u7565", "\u7ecf\u9a8c", "\u9762\u7ecf", "\u7b80\u5386", "\u907f\u5751", "\u8f6c\u884c"],
        },
        "generic": {
            "match_any": [],
            "prefix_templates": [
                "\u6709\u4ec0\u4e48{topic}\u63a8\u8350",
                "{topic}\u600e\u4e48\u9009",
                "\u5982\u4f55\u5f00\u59cb{topic}",
                "\u65b0\u624b\u600e\u4e48\u5165\u95e8{topic}",
                "{topic}\u9002\u5408\u4ec0\u4e48\u4eba",
                "{topic}\u8981\u6ce8\u610f\u4ec0\u4e48",
            ],
            "suffix_templates": ["\u63a8\u8350", "\u653b\u7565", "\u5165\u95e8", "\u907f\u5751", "\u6307\u5357", "\u7ecf\u9a8c"],
        },
    },
}

REFINEMENT_SCORING_DEFAULTS: dict[str, Any] = {
    "title_refinement_min_score": 2.5,
    "title_refinement_strong_tokens": [
        "\u6d41\u7a0b",
        "\u9884\u7b97",
        "\u9762\u8bd5",
        "\u7b80\u5386",
        "\u51c6\u5907",
        "\u8def\u7ebf",
        "\u65b9\u6848",
        "\u8d44\u6599",
        "\u6e05\u5355",
        "\u95ee\u9898",
        "\u5bf9\u6bd4",
        "\u6210\u5206",
        "\u987a\u5e8f",
        "\u7ecf\u9a8c",
        "\u89c4\u5212",
        "\u8f6c\u884c",
        "\u5165\u884c",
        "\u52a0\u76df",
        "\u5f00\u5e97",
        "\u526f\u4f5c\u7528"
    ],
    "title_refinement_weak_tokens": [
        "\u5206\u4eab",
        "\u8bb0\u5f55",
        "\u65e5\u5e38",
        "\u5408\u96c6",
        "\u6c47\u603b",
        "\u6a21\u677f",
        "\u81ea\u7528",
        "\u6536\u85cf",
        "\u622a\u56fe",
        "vlog"
    ],
    "title_refinement_trailing_noise_suffixes": [
        "\u5206\u4eab",
        "\u8bb0\u5f55",
        "\u65e5\u5e38",
        "\u5408\u96c6",
        "\u6c47\u603b",
        "\u5b9e\u5f55",
        "\u5b9e\u62cd",
        "\u6a21\u677f",
        "\u6559\u7a0b"
    ],
}


TITLE_SUFFIX_RE = re.compile(
    r"(推荐|攻略|避坑|测评|对比|需求|经验|项目|兼职|口碑|开箱|资料|规划|预算|方案|风格|使用顺序|成分|时间安排|哪个好用|值不值得买)$"
)


def iter_unique(values: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        value = normalize_text(value)
        if value and value not in seen:
            result.append(value)
            seen.add(value)
    return result


def _deep_merge(base: Any, override: Any) -> Any:
    if isinstance(base, dict) and isinstance(override, dict):
        merged = dict(base)
        for key, value in override.items():
            merged[key] = _deep_merge(merged.get(key), value)
        return merged
    if override is None:
        return base
    return override


def resolve_keyword_derivation_config(config: dict[str, Any] | None = None) -> dict[str, Any]:
    discovery_cfg = ((config or {}).get("discovery") or {}) if isinstance(config, dict) else {}
    source = discovery_cfg.get("keyword_derivation") or {}
    overrides = discovery_cfg.get("keyword_derivation_overrides") or {}
    merged = _deep_merge(DEFAULT_KEYWORD_DERIVATION, source)
    merged = _deep_merge(merged, EXPANDED_KEYWORD_DERIVATION_DEFAULTS)
    merged = _deep_merge(merged, REFINEMENT_SCORING_DEFAULTS)
    return _deep_merge(merged, overrides)


def classify_topic_family(topic: str, config: dict[str, Any] | None = None) -> str:
    text = normalize_text(topic).lower()
    derivation = resolve_keyword_derivation_config(config)
    families = derivation.get("families") or {}
    for family, payload in families.items():
        if family == "generic":
            continue
        match_any = [normalize_text(value).lower() for value in (payload.get("match_any") or []) if normalize_text(value)]
        if any(token and token in text for token in match_any):
            return family
    return "generic"


def expand_keywords(topic: str, seed_keywords: list[str] | None = None, limit: int = 12, config: dict[str, Any] | None = None) -> list[str]:
    core = normalize_text(topic)
    if not core:
        return []
    derivation = resolve_keyword_derivation_config(config)
    families = derivation.get("families") or {}
    family_name = classify_topic_family(core, config)
    family = families.get(family_name) or families.get("generic") or {}
    prefixes = [normalize_text(str(template).format(topic=core)) for template in (family.get("prefix_templates") or [])]
    suffix_keywords = [f"{core}{normalize_text(suffix)}" for suffix in (family.get("suffix_templates") or []) if normalize_text(suffix)]
    keywords = [normalize_text(value) for value in (seed_keywords or []) if normalize_text(value)]
    keywords.extend(prefixes)
    keywords.extend(suffix_keywords)
    return iter_unique(keywords)[: max(0, int(limit))]


def first_round_search_limit(config: dict[str, Any] | None = None, search_limit: int = 12) -> int:
    derivation = resolve_keyword_derivation_config(config)
    configured = int(derivation.get("first_round_search_limit", 6) or 6)
    resolved_search_limit = max(1, int(search_limit or 12))
    return max(1, min(configured, resolved_search_limit))


def extract_title_refined_keywords(
    topic: str,
    titles: list[str],
    *,
    existing_keywords: list[str] | None = None,
    limit: int = 6,
    config: dict[str, Any] | None = None,
) -> list[str]:
    derivation = resolve_keyword_derivation_config(config)
    if not bool(derivation.get("title_refinement_enabled", True)):
        return []

    core = normalize_text(topic)
    if not core:
        return []

    stopwords = {normalize_text(word) for word in derivation.get("stopwords") or [] if normalize_text(word)}
    min_occurrences = max(1, int(derivation.get("title_refinement_min_occurrences", 2) or 2))
    min_length = max(1, int(derivation.get("title_refinement_min_length", 2) or 2))
    max_length = max(min_length, int(derivation.get("title_refinement_max_length", 16) or 16))
    requested_limit = max(0, int(limit))
    existing = set(iter_unique(list(existing_keywords or [])))

    suffix_counter: Counter[str] = Counter()
    prefix_counter: Counter[str] = Counter()
    for raw_title in titles:
        title = normalize_text(raw_title)
        if not title or core not in title:
            continue
        for piece in re.split(r"[，。！？、\s/|]+", title):
            piece = normalize_text(piece)
            if not piece or core not in piece:
                continue
            if piece == core:
                continue
            if len(piece) < len(core) + min_length or len(piece) > len(core) + max_length:
                continue
            if piece.startswith(core):
                suffix = normalize_text(piece[len(core) :])
                suffix = TITLE_SUFFIX_RE.sub(lambda match: normalize_text(match.group(1)), suffix)
                if suffix and suffix not in stopwords and min_length <= len(suffix) <= max_length:
                    suffix_counter[suffix] += 1
            elif piece.endswith(core):
                prefix = normalize_text(piece[: -len(core)])
                if prefix and prefix not in stopwords and min_length <= len(prefix) <= max_length:
                    prefix_counter[prefix] += 1

    refined: list[str] = []
    for prefix, count in prefix_counter.most_common():
        if count < min_occurrences:
            continue
        candidate = f"{prefix}{core}"
        if candidate not in existing:
            refined.append(candidate)
            existing.add(candidate)
        if len(refined) >= requested_limit:
            return refined

    for suffix, count in suffix_counter.most_common():
        if count < min_occurrences:
            continue
        candidate = f"{core}{suffix}"
        if candidate not in existing:
            refined.append(candidate)
            existing.add(candidate)
        if len(refined) >= requested_limit:
            return refined
    return refined


def _strip_trailing_noise(text: str, derivation: dict[str, Any]) -> str:
    value = normalize_text(text)
    suffixes = [normalize_text(item) for item in (derivation.get("title_refinement_trailing_noise_suffixes") or []) if normalize_text(item)]
    changed = True
    while changed and value:
        changed = False
        for suffix in suffixes:
            if suffix and value.endswith(suffix) and len(value) > len(suffix):
                value = normalize_text(value[: -len(suffix)])
                changed = True
                break
    return value


def _score_refined_candidate(topic: str, candidate: str, count: int, derivation: dict[str, Any]) -> float:
    core = normalize_text(topic)
    text = normalize_text(candidate)
    if not core or not text:
        return 0.0
    score = float(count) * 2.0
    extra_length = max(0, len(text) - len(core))
    if extra_length >= 10:
        score -= 0.8
    if extra_length >= 14:
        score -= 0.8
    if re.search(r"\d", text):
        score -= 0.3
    strong_tokens = [normalize_text(item) for item in (derivation.get("title_refinement_strong_tokens") or []) if normalize_text(item)]
    weak_tokens = [normalize_text(item) for item in (derivation.get("title_refinement_weak_tokens") or []) if normalize_text(item)]
    if any(token and token in text for token in strong_tokens):
        score += 0.6
    weak_hits = sum(1 for token in weak_tokens if token and token in text)
    score -= weak_hits * 0.5
    if "?" in text or "？" in text:
        score -= 0.2
    return round(score, 3)


def extract_title_refined_keyword_details(
    topic: str,
    titles: list[str],
    *,
    existing_keywords: list[str] | None = None,
    limit: int = 6,
    config: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    derivation = resolve_keyword_derivation_config(config)
    if not bool(derivation.get("title_refinement_enabled", True)):
        return []

    core = normalize_text(topic)
    if not core:
        return []

    stopwords = {normalize_text(word) for word in derivation.get("stopwords") or [] if normalize_text(word)}
    min_occurrences = max(1, int(derivation.get("title_refinement_min_occurrences", 2) or 2))
    min_length = max(1, int(derivation.get("title_refinement_min_length", 2) or 2))
    max_length = max(min_length, int(derivation.get("title_refinement_max_length", 16) or 16))
    min_score = float(derivation.get("title_refinement_min_score", 2.5) or 2.5)
    requested_limit = max(0, int(limit))
    existing = set(iter_unique(list(existing_keywords or [])))

    prefix_counter: Counter[str] = Counter()
    suffix_counter: Counter[str] = Counter()
    for raw_title in titles:
        title = normalize_text(raw_title)
        if not title or core not in title:
            continue
        for piece in re.split(r"[锛屻€傦紒锛熴€乗s/|]+", title):
            piece = normalize_text(piece)
            if not piece or core not in piece or piece == core:
                continue
            if piece.startswith(core):
                suffix = _strip_trailing_noise(normalize_text(piece[len(core) :]), derivation)
                suffix = TITLE_SUFFIX_RE.sub(lambda match: normalize_text(match.group(1)), suffix)
                if suffix and suffix not in stopwords and min_length <= len(suffix) <= max_length:
                    suffix_counter[suffix] += 1
            elif piece.endswith(core):
                prefix = _strip_trailing_noise(normalize_text(piece[: -len(core)]), derivation)
                if prefix and prefix not in stopwords and min_length <= len(prefix) <= max_length:
                    prefix_counter[prefix] += 1

    details: list[dict[str, Any]] = []
    for prefix, count in prefix_counter.items():
        if count < min_occurrences:
            continue
        candidate = normalize_text(f"{prefix}{core}")
        if candidate in existing:
            continue
        score = _score_refined_candidate(core, candidate, count, derivation)
        if score < min_score:
            continue
        details.append({"keyword": candidate, "count": count, "score": score, "source_kind": "prefix"})
    for suffix, count in suffix_counter.items():
        if count < min_occurrences:
            continue
        candidate = normalize_text(f"{core}{suffix}")
        if candidate in existing:
            continue
        score = _score_refined_candidate(core, candidate, count, derivation)
        if score < min_score:
            continue
        details.append({"keyword": candidate, "count": count, "score": score, "source_kind": "suffix"})

    details.sort(key=lambda item: (float(item.get("score", 0)), int(item.get("count", 0)), -len(str(item.get("keyword") or ""))), reverse=True)
    return details[:requested_limit]


def extract_title_refined_keywords(
    topic: str,
    titles: list[str],
    *,
    existing_keywords: list[str] | None = None,
    limit: int = 6,
    config: dict[str, Any] | None = None,
) -> list[str]:
    details = extract_title_refined_keyword_details(
        topic,
        titles,
        existing_keywords=existing_keywords,
        limit=limit,
        config=config,
    )
    return [str(item.get("keyword") or "") for item in details if normalize_text(item.get("keyword") or "")]
