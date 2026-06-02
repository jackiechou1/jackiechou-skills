#!/usr/bin/env python3
from __future__ import annotations

import csv
import json
import re
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from scripts.shared._common import find_skill_root, normalize_text, save_json, sha8, similarity, slugify

QUERY_PATTERNS = {
    "recommendation": ["推荐", "最好", "最佳", "top", "排名", "哪个好", "求推荐", "有没有好的"],
    "review": ["测评", "评测", "对比", "区别", "vs", "优缺点"],
    "guide": ["攻略", "教程", "怎么", "如何", "方法", "步骤", "指南"],
    "redflag": ["避雷", "踩坑", "不推荐", "别买", "差评", "吐槽"],
    "research": ["调研", "需求", "痛点", "场景", "用户", "问题", "吐槽"],
}
NOISE_WORDS = frozenset({"推荐", "最好", "最佳", "求", "有没有", "哪个", "怎么样", "吗", "请问", "想问"})
SUFFIXES = {
    "recommendation": ["推荐", "攻略", "避雷", "怎么选", "值不值得买"],
    "review": ["测评", "对比", "真实体验", "优缺点", "吐槽"],
    "guide": ["教程", "攻略", "入门", "新手", "保姆级"],
    "redflag": ["避雷", "踩坑", "别买", "缺点", "吐槽"],
    "research": ["需求", "痛点", "吐槽", "建议", "使用场景", "用户反馈"],
    "generic": ["推荐", "攻略", "体验", "吐槽", "需求"],
}
SCENE_SUFFIXES = ["学生党", "宝妈", "新手", "通勤", "副业", "预算有限"]
SIGNAL_HINTS = ["求", "想要", "有没有", "怎么", "怎么办", "吐槽", "避雷", "坑", "难用", "推荐"]
PURE_EMOJI_RE = re.compile(r"^[\W_\s]+$", flags=re.UNICODE)
DEFAULT_KEYWORDS = {
    "demand": ["求", "想要", "有没有", "推荐", "怎么做", "怎么弄", "怎么搞", "如何", "哪里买", "求教程", "跪求", "请问", "想买", "值得买吗", "能不能", "路线图"],
    "pain": ["怎么办", "为什么", "为啥", "难受", "头疼", "崩溃", "救命", "烦", "焦虑", "emo", "破防", "不会", "坚持不下来", "卡住", "太麻烦"],
    "complaint": ["吐槽", "踩雷", "避雷", "失望", "骗", "割韭菜", "坑", "烂", "垃圾", "难用", "后悔", "不推荐", "差评", "无语", "别买", "客服", "更新后", "越来越难用"],
    "blacklist": ["v我", "加群", "私聊", "主页", "wx", "vx", "进群", "引流", "代购", "代理"],
    "specificity_hints": ["预算", "以内", "以上", "学生", "宝妈", "通勤", "面试", "副业", "Mac", "0基础", "新手", "深圳", "北京", "下周", "明天"],
    "urgency_high": ["急", "马上", "立刻", "下周", "明天", "今天", "赶紧"],
    "urgency_medium": ["最近", "这两天", "尽快", "近期"],
    "emotion_hints": ["真的", "崩溃", "焦虑", "无语", "头疼", "难受", "烦", "每次", "用了", "一直", "根本"],
    "action_hints": ["付费也行", "多少钱", "哪里学", "怎么买", "预算", "能学", "能跑", "付费", "推荐一个"],
    "sarcasm_patterns": ["真.+呢", "谢谢.+呢", "可真.+啊", "真棒", "太好了吧"],
}


def iter_unique(values: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        value = normalize_text(value)
        if value and value not in seen:
            result.append(value)
            seen.add(value)
    return result


def classify_query(topic: str) -> str:
    lowered = topic.lower()
    for label, patterns in QUERY_PATTERNS.items():
        if any(p in lowered for p in patterns):
            return label
    return "generic"


def expand_keywords(topic: str, seed_keywords: list[str] | None = None, limit: int = 12) -> list[str]:
    parts = [part for part in normalize_text(topic).split() if part not in NOISE_WORDS]
    core = " ".join(parts) if parts else normalize_text(topic)
    suffixes = SUFFIXES.get(classify_query(topic), SUFFIXES["generic"])
    keywords = [normalize_text(topic)] + [normalize_text(v) for v in (seed_keywords or []) if normalize_text(v)]
    if core:
        keywords += [f"{core}{s}" for s in suffixes]
        keywords += [f"{core} {s}" for s in suffixes[:2]]
        keywords += [f"{core}{s}" for s in SCENE_SUFFIXES[:3]]
        keywords += [f"{core} {s}" for s in SCENE_SUFFIXES[3:]]
        if "需求" not in topic:
            keywords.append(f"{core} 需求")
        if "痛点" not in topic:
            keywords.append(f"{core} 痛点")
        if "吐槽" not in topic:
            keywords.append(f"{core} 吐槽")
    return iter_unique(keywords)[:limit]


def derive_search_keywords(topic: str, seed_keywords: list[str] | None = None, limit: int = 12) -> list[str]:
    core = normalize_text(topic)
    if not core:
        return []

    prefix_templates = [
        "有什么{topic}推荐",
        "怎么找{topic}",
        "怎么做{topic}",
        "如何开始{topic}",
        "新手怎么做{topic}",
        "上班族怎么做{topic}",
    ]
    suffix_templates = {
        "recommendation": ["推荐", "攻略", "避坑", "项目", "兼职", "路子"],
        "review": ["测评", "对比", "体验", "优缺点", "避坑", "值不值得"],
        "guide": ["攻略", "教程", "入门", "新手", "路线", "方法"],
        "redflag": ["避坑", "雷区", "骗局", "套路", "吐槽", "风险"],
        "research": ["需求", "痛点", "吐槽", "建议", "场景", "反馈"],
        "generic": ["推荐", "攻略", "需求", "避坑", "项目", "兼职"],
    }

    suffixes = suffix_templates.get(classify_query(core), suffix_templates["generic"])
    prefixes = [template.format(topic=core) for template in prefix_templates]
    suffix_keywords = [f"{core}{suffix}" for suffix in suffixes]
    keywords = [normalize_text(value) for value in (seed_keywords or []) if normalize_text(value)]
    keywords.extend(prefixes)
    keywords.extend(suffix_keywords)
    return iter_unique(keywords)[: max(0, int(limit))]


def expand_keywords(topic: str, seed_keywords: list[str] | None = None, limit: int = 12) -> list[str]:
    return derive_search_keywords(topic, seed_keywords=seed_keywords, limit=limit)


def _topic_keyword_family(topic: str) -> str:
    text = normalize_text(topic).lower()
    family_keywords = {
        "money": ["副业", "兼职", "赚钱", "变现", "创业", "项目", "开店", "接单", "摆摊"],
        "product": ["产品", "工具", "软件", "app", "平台", "系统", "插件", "品牌", "耳机", "手机", "电脑"],
        "beauty": ["护肤", "美妆", "化妆", "面膜", "精华", "粉底", "口红", "防晒", "祛痘", "洗发"],
        "study": ["考研", "考公", "考编", "学习", "备考", "英语", "雅思", "课程", "刷题", "论文"],
        "health": ["减肥", "健身", "跑步", "瘦身", "养生", "饮食", "睡眠", "体脂"],
        "home": ["装修", "家装", "租房", "家具", "家电", "收纳", "卧室", "客厅", "通勤"],
    }
    for family, keywords in family_keywords.items():
        if any(keyword in text for keyword in keywords):
            return family
    return "generic"


def derive_search_keywords(topic: str, seed_keywords: list[str] | None = None, limit: int = 12) -> list[str]:
    core = normalize_text(topic)
    if not core:
        return []

    family = _topic_keyword_family(core)
    prefix_templates_by_family = {
        "money": [
            "有什么{topic}推荐",
            "怎么找{topic}",
            "怎么做{topic}",
            "如何开始{topic}",
            "新手怎么做{topic}",
            "上班族怎么做{topic}",
        ],
        "product": [
            "有什么{topic}推荐",
            "{topic}怎么选",
            "{topic}哪个好用",
            "{topic}值得买吗",
            "新手怎么选{topic}",
            "{topic}怎么避坑",
        ],
        "beauty": [
            "有什么{topic}推荐",
            "{topic}怎么选",
            "{topic}怎么用",
            "新手怎么开始{topic}",
            "{topic}适合什么肤质",
            "{topic}怎么避坑",
        ],
        "study": [
            "怎么开始{topic}",
            "{topic}怎么准备",
            "{topic}怎么学",
            "{topic}需要报班吗",
            "新手怎么准备{topic}",
            "{topic}资料怎么找",
        ],
        "health": [
            "怎么开始{topic}",
            "{topic}怎么坚持",
            "{topic}怎么吃",
            "{topic}需要注意什么",
            "新手怎么做{topic}",
            "{topic}怎么避坑",
        ],
        "home": [
            "有什么{topic}推荐",
            "{topic}怎么选",
            "{topic}怎么装",
            "{topic}要注意什么",
            "新手怎么做{topic}",
            "{topic}怎么避坑",
        ],
        "generic": [
            "有什么{topic}推荐",
            "{topic}怎么选",
            "{topic}怎么做",
            "如何开始{topic}",
            "新手怎么入门{topic}",
            "{topic}要注意什么",
        ],
    }
    suffix_templates_by_family = {
        "money": ["推荐", "攻略", "需求", "避坑", "项目", "兼职"],
        "product": ["推荐", "测评", "对比", "避坑", "口碑", "开箱"],
        "beauty": ["推荐", "攻略", "测评", "避坑", "使用顺序", "成分"],
        "study": ["攻略", "经验", "资料", "规划", "时间安排", "避坑"],
        "health": ["攻略", "计划", "食谱", "经验", "避坑", "打卡"],
        "home": ["攻略", "清单", "避坑", "预算", "方案", "风格"],
        "generic": ["推荐", "攻略", "需求", "避坑", "项目", "经验"],
    }

    prefixes = [template.format(topic=core) for template in prefix_templates_by_family.get(family, prefix_templates_by_family["generic"])]
    suffix_keywords = [f"{core}{suffix}" for suffix in suffix_templates_by_family.get(family, suffix_templates_by_family["generic"])]
    keywords = [normalize_text(value) for value in (seed_keywords or []) if normalize_text(value)]
    keywords.extend(prefixes)
    keywords.extend(suffix_keywords)
    return iter_unique(keywords)[: max(0, int(limit))]


def expand_keywords(topic: str, seed_keywords: list[str] | None = None, limit: int = 12) -> list[str]:
    return derive_search_keywords(topic, seed_keywords=seed_keywords, limit=limit)


def _tokenize(text: str) -> set[str]:
    value = normalize_text(text).lower()
    if len(value) < 2:
        return {value} if value else set()
    return {value[i : i + 2] for i in range(len(value) - 1)}


def relevance_score(title: str, snippet: str, query: str) -> float:
    q = _tokenize(query)
    if not q:
        return 0.5
    title_tokens = _tokenize(title)
    snippet_tokens = _tokenize(snippet[:200])
    doc = title_tokens | snippet_tokens
    if not doc:
        return 0.0
    coverage = len(q & doc) / len(q)
    precision = len(q & doc) / max(len(doc), 1)
    title_coverage = len(q & title_tokens) / len(q)
    title_bonus = 0.15 if title_coverage >= 0.5 else 0.0
    return min(1.0, max(0.05, round(0.60 * (coverage**1.35) + 0.25 * precision + title_bonus, 3)))


def signal_density(texts: list[str]) -> int:
    merged = " ".join(normalize_text(t) for t in texts)
    return sum(1 for hint in SIGNAL_HINTS if hint in merged)


def load_rows(path: Path) -> list[dict[str, Any]]:
    if path.suffix.lower() == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("json input must be a list")
        return [normalize_row(row) for row in data]
    if path.suffix.lower() == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            return [normalize_row(row) for row in csv.DictReader(handle)]
    raise ValueError("only .json or .csv supported")


def normalize_row(row: dict[str, Any]) -> dict[str, Any]:
    is_reply = row.get("is_reply")
    if isinstance(is_reply, str):
        is_reply = is_reply.lower() == "true"
    return {
        "comment_id": str(row.get("comment_id") or row.get("id") or ""),
        "parent_comment_id": str(row.get("parent_comment_id") or ""),
        "is_reply": bool(is_reply),
        "user_id": str(row.get("user_id") or row.get("userId") or row.get("uid") or ""),
        "user_name": normalize_text(row.get("user_name") or row.get("nickname") or ""),
        "note_id": str(row.get("note_id") or ""),
        "note_url": str(row.get("note_url") or ""),
        "note_title": normalize_text(row.get("note_title") or ""),
        "content": normalize_text(row.get("content") or ""),
        "published_at": str(row.get("published_at") or ""),
        "like_count": int(float(row.get("like_count") or 0)),
        "raw_comment": row.get("raw_comment") if isinstance(row.get("raw_comment"), dict) else row,
    }


def resolve_keyword_config(config: dict[str, Any] | None = None) -> dict[str, Any]:
    cfg = dict(DEFAULT_KEYWORDS)
    source = (((config or {}).get("signals") or {}).get("keywords") or {}) if isinstance(config, dict) else {}
    for key, value in source.items():
        cfg[key] = value
    return cfg


def is_blacklisted(text: str, keyword_cfg: dict[str, Any]) -> bool:
    return any(k in text for k in keyword_cfg.get("blacklist", []))


def is_noise(text: str, min_length: int = 4) -> bool:
    if len(text) < min_length or PURE_EMOJI_RE.match(text):
        return True
    compact = text.replace("哈", "").replace("h", "").replace("H", "")
    return not compact.strip()


def hit_keywords(text: str, keywords: list[str]) -> list[str]:
    return [k for k in keywords if k in text]


def classify_signal(text: str, keyword_cfg: dict[str, Any]) -> tuple[str | None, list[str]]:
    demand_hits = hit_keywords(text, keyword_cfg.get("demand", []))
    pain_hits = hit_keywords(text, keyword_cfg.get("pain", []))
    complaint_hits = hit_keywords(text, keyword_cfg.get("complaint", []))
    counts = {"demand": len(demand_hits), "pain": len(pain_hits), "complaint": len(complaint_hits)}
    best = max(counts, key=counts.get)
    if counts[best] == 0:
        if ("?" in text or "？" in text) and any(t in text for t in ["想", "希望", "需要"]):
            return "demand", ["问句", "需要"]
        return None, []
    return best, {"demand": demand_hits, "pain": pain_hits, "complaint": complaint_hits}[best]


def extract_object(text: str) -> str:
    patterns = [
        r"求一?[份个款套]?([^，。！？!?]{2,18})",
        r"有没有([^，。！？!?]{2,18})",
        r"推荐一?[个款套]?([^，。！？!?]{2,18})",
        r"适合([^，。！？!?]{2,18})",
        r"想买([^，。！？!?]{2,18})",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip(" ，。！？!?")[:24]
    return ""


def build_summary(text: str, signal_type: str, hits: list[str]) -> str:
    ext = extract_object(text)
    if signal_type == "demand":
        return f"求{ext}"[:24] if ext else ("需求：" + (hits[0] if hits else text[:12]))[:24]
    if signal_type == "pain":
        return f"痛点：{ext}"[:24] if ext else ("痛点：" + (hits[0] if hits else text[:12]))[:24]
    return ("吐槽：" + (ext or (hits[0] if hits else text[:12])))[:24]


def specificity_score(text: str, keyword_cfg: dict[str, Any]) -> float:
    score = 0.1
    if len(text) >= 16:
        score += 0.2
    if any(h in text for h in keyword_cfg.get("specificity_hints", [])):
        score += 0.3
    if re.search(r"\d", text):
        score += 0.2
    if any(t in text for t in ["以内", "以上", "最好", "适合", "预算", "+"]):
        score += 0.2
    return round(min(1.0, score), 2)


def urgency_score(text: str, keyword_cfg: dict[str, Any]) -> float:
    if any(k in text for k in keyword_cfg.get("urgency_high", [])):
        return 1.0
    if any(k in text for k in keyword_cfg.get("urgency_medium", [])):
        return 0.7
    if any(t in text for t in ["想", "希望", "计划"]):
        return 0.4
    return 0.1


def emotion_score(text: str, keyword_cfg: dict[str, Any]) -> float:
    score = 0.1
    if any(k in text for k in keyword_cfg.get("emotion_hints", [])):
        score += 0.5
    if any(t in text for t in ["我", "用了", "每次", "一直", "根本"]):
        score += 0.2
    if "!" in text or "！" in text:
        score += 0.1
    return round(min(1.0, score), 2)


def action_cost_score(text: str, keyword_cfg: dict[str, Any]) -> float:
    if any(k in text for k in keyword_cfg.get("action_hints", [])):
        return 1.0 if any(t in text for t in ["付费", "多少钱", "预算"]) else 0.7
    if any(t in text for t in ["免费", "白嫖"]):
        return 0.4
    return 0.1


def sarcasm_flag(text: str, keyword_cfg: dict[str, Any]) -> bool:
    return any(re.search(pattern, text) for pattern in keyword_cfg.get("sarcasm_patterns", []))


def cluster_key(signal_type: str, summary: str) -> str:
    base = re.sub(r"[^\w\u4e00-\u9fff]+", "-", summary.lower()).strip("-")
    return f"{signal_type}-{base or 'signal'}"


def build_initial_signals(rows: list[dict[str, Any]], *, keyword_cfg: dict[str, Any], min_length: int = 4) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    signals: list[dict[str, Any]] = []
    metrics = {
        "input_comments": len(rows),
        "dropped_noise": 0,
        "dropped_blacklist": 0,
        "l1_hits": 0,
    }
    for row in rows:
        text = row["content"]
        if not text or is_noise(text, min_length=min_length):
            metrics["dropped_noise"] += 1
            continue
        if is_blacklisted(text, keyword_cfg):
            metrics["dropped_blacklist"] += 1
            continue
        signal_type, hits = classify_signal(text, keyword_cfg)
        if not signal_type:
            continue
        summary = build_summary(text, signal_type, hits)
        metrics["l1_hits"] += 1
        signals.append(
            {
                "note_id": row["note_id"],
                "note_title": row.get("note_title", ""),
                "note_url": row["note_url"],
                "comment_id": row["comment_id"],
                "user_id_hash": sha8(row.get("user_id", "anonymous") or "anonymous"),
                "content": text,
                "like_count": int(row.get("like_count", 0) or 0),
                "published_at": row.get("published_at", ""),
                "signal_type": signal_type,
                "l1_hit_keywords": hits,
                "l2_passed": False,
                "summary": summary,
                "cluster_id": cluster_key(signal_type, summary),
                "cluster_label": summary,
                "cluster_count": 1,
                "cluster_note_count": 1,
                "is_suspected_sarcasm": sarcasm_flag(text, keyword_cfg),
                "score_breakdown": {
                    "specificity": specificity_score(text, keyword_cfg),
                    "urgency": urgency_score(text, keyword_cfg),
                    "emotion_authenticity": emotion_score(text, keyword_cfg),
                    "action_cost_willingness": action_cost_score(text, keyword_cfg),
                    "repetition": 0.1,
                },
                "real_demand_score": 0.0,
                "raw_comment": row,
            }
        )
    return signals, metrics


def dedupe_signals(rows: list[dict[str, Any]], threshold: float = 0.85) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    deduped: list[dict[str, Any]] = []
    merged_count = 0
    for row in rows:
        merged = False
        for existing in deduped:
            if row["note_id"] != existing["note_id"] or row["signal_type"] != existing["signal_type"]:
                continue
            if similarity(row["content"], existing["content"]) >= threshold:
                existing["duplicate_count"] += 1
                existing["like_count"] = max(existing["like_count"], row["like_count"])
                existing["related_comment_ids"].append(row["comment_id"])
                merged = True
                merged_count += 1
                break
        if not merged:
            row = dict(row)
            row["duplicate_count"] = 1
            row["related_comment_ids"] = [row["comment_id"]]
            deduped.append(row)
    return deduped, {"deduped_rows": len(deduped), "merged_rows": merged_count}


def apply_l2_openai(records: list[dict[str, Any]], base_url: str, api_key: str, model: str, batch_size: int = 15) -> list[dict[str, Any]]:
    if not (base_url and api_key and model):
        raise ValueError("openai compatible mode needs base_url, api_key, and model")
    results: list[dict[str, Any]] = []
    schema = [{"comment_id": "comment id", "signal_type": "demand|pain|complaint|discard", "real_demand_score": 0.78, "score_breakdown": {"specificity": 0.9, "urgency": 0.5, "emotion_authenticity": 0.7, "action_cost_willingness": 0.8, "repetition": 0.3}, "is_suspected_sarcasm": False, "detail": {"object": "需求或吐槽对象", "constraints": ["约束1"], "urgency": "low|medium|high", "evidence": "关键证据"}}]
    for i in range(0, len(records), batch_size):
        batch = records[i : i + batch_size]
        prompt = (
            "你是小红书评论需求挖掘专家。请只输出 JSON 数组。目标：对每条评论判断它属于 demand / pain / complaint / discard 哪一类，并给出真需求评分。"
            "评分维度：specificity, urgency, emotion_authenticity, action_cost_willingness, repetition。"
            "如果评论是玩笑、跟风、噪声或广告，signal_type=discard。输出示例："
            + json.dumps(schema, ensure_ascii=False)
            + "\n待分析评论："
            + json.dumps(batch, ensure_ascii=False)
        )
        payload = {"model": model, "messages": [{"role": "system", "content": "你是资深用户研究员，只输出任务要求的 JSON。"}, {"role": "user", "content": prompt}], "temperature": 0.2}
        req = urllib.request.Request(
            url=f"{base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            body = json.loads(resp.read().decode("utf-8"))
        content = body["choices"][0]["message"]["content"].strip()
        if content.startswith("```"):
            lines = content.splitlines()
            content = "\n".join(lines[1:-1]).strip() if len(lines) >= 3 else content
        data = json.loads(content)
        if not isinstance(data, list):
            raise ValueError("llm output must be a json list")
        results.extend(data)
    by_id = {str(x.get("comment_id")): x for x in results}
    enriched: list[dict[str, Any]] = []
    for record in records:
        item = by_id.get(record["comment_id"], {})
        signal_type = item.get("signal_type") or record["signal_type"]
        if signal_type == "discard":
            continue
        breakdown = item.get("score_breakdown") or {}
        detail = item.get("detail") or {}
        record = dict(record)
        record["signal_type"] = signal_type
        record["real_demand_score"] = float(item.get("real_demand_score", record["real_demand_score"]))
        record["score_breakdown"] = {
            "specificity": float(breakdown.get("specificity", record["score_breakdown"]["specificity"])),
            "urgency": float(breakdown.get("urgency", record["score_breakdown"]["urgency"])),
            "emotion_authenticity": float(breakdown.get("emotion_authenticity", record["score_breakdown"]["emotion_authenticity"])),
            "action_cost_willingness": float(breakdown.get("action_cost_willingness", record["score_breakdown"]["action_cost_willingness"])),
            "repetition": float(breakdown.get("repetition", record["score_breakdown"]["repetition"])),
        }
        record["is_suspected_sarcasm"] = bool(item.get("is_suspected_sarcasm", record["is_suspected_sarcasm"]))
        record["semantic_detail"] = detail
        record["summary"] = normalize_text(detail.get("object") or record["summary"])[:24]
        record["l2_passed"] = True
        enriched.append(record)
    return enriched


def finalize_scores(signals: list[dict[str, Any]], keyword_cfg: dict[str, Any]) -> list[dict[str, Any]]:
    counts = Counter(s["cluster_id"] for s in signals)
    for s in signals:
        count = counts[s["cluster_id"]]
        repetition = 1.0 if count >= 10 else 0.7 if count >= 3 else 0.4 if count >= 2 else 0.1
        s["score_breakdown"]["repetition"] = repetition
        b = s["score_breakdown"]
        s["real_demand_score"] = round(
            b["specificity"] * 0.3 + b["urgency"] * 0.2 + b["emotion_authenticity"] * 0.2 + b["action_cost_willingness"] * 0.2 + b["repetition"] * 0.1,
            2,
        )
        s["demand_detail"] = (
            {"object": extract_object(s["content"]) or s["summary"], "constraints": [h for h in keyword_cfg.get("specificity_hints", []) if h in s["content"]][:4], "urgency": "high" if b["urgency"] >= 1.0 else "medium" if b["urgency"] >= 0.7 else "low"}
            if s["signal_type"] == "demand"
            else None
        )
        s["pain_detail"] = ({"pain_type": s["summary"], "evidence": s["content"][:120]} if s["signal_type"] == "pain" else None)
        s["complaint_detail"] = ({"object": extract_object(s["content"]) or s["summary"], "evidence": s["content"][:120]} if s["signal_type"] == "complaint" else None)
    return signals


def build_signal_summary(rows: list[dict[str, Any]], raw_count: int, threshold: float, observe_threshold: float, top_clusters: list[dict[str, Any]] | None = None, top_cluster_limit: int = 20) -> dict[str, Any]:
    by_type = Counter(r["signal_type"] for r in rows)
    true_demands = [r for r in rows if r["signal_type"] == "demand" and r["real_demand_score"] >= threshold]
    observe_rows = [r for r in rows if observe_threshold <= r["real_demand_score"] < threshold]
    clusters: dict[str, dict[str, Any]] = defaultdict(lambda: {"count": 0, "signal_type": "", "summary": "", "note_ids": set(), "samples": []})
    for r in rows:
        c = clusters[r["cluster_id"]]
        c["count"] += 1
        c["signal_type"] = r["signal_type"]
        c["summary"] = r.get("cluster_label") or r["summary"]
        c["note_ids"].add(r["note_id"])
        if len(c["samples"]) < 3:
            c["samples"].append(r["content"])
    if top_clusters is None:
        top_clusters = [
            {"cluster_id": cid, "signal_type": v["signal_type"], "summary": v["summary"], "count": v["count"], "note_count": len(v["note_ids"]), "samples": v["samples"]}
            for cid, v in clusters.items()
        ]
        top_clusters.sort(key=lambda x: x["count"], reverse=True)
    return {
        "raw_comment_count": raw_count,
        "signal_count": len(rows),
        "hit_ratio": round(len(rows) / raw_count, 4) if raw_count else 0.0,
        "by_type": dict(by_type),
        "true_demand_count": len(true_demands),
        "observe_pool_count": len(observe_rows),
        "top_clusters": top_clusters[:top_cluster_limit],
    }


def _signal_type_label(signal_type: str) -> str:
    mapping = {
        "demand": "需求",
        "pain": "痛点",
        "complaint": "吐槽",
    }
    return mapping.get(signal_type, signal_type or "未知")


def _follow_up_label(row: dict[str, Any], threshold: float) -> str:
    score = float(row.get("real_demand_score", 0) or 0)
    signal_type = str(row.get("signal_type") or "")
    if signal_type == "demand" and score >= threshold:
        return "优先跟进"
    if signal_type in {"pain", "complaint"} and score >= threshold:
        return "优先回应"
    if score >= 0.3:
        return "继续观察"
    return "低优先级"


def write_csv(path: Path, rows: list[dict[str, Any]], true_demand_only: bool = False, threshold: float = 0.6) -> None:
    fields = ["序号", "信号类型", "跟进建议", "需求评分", "摘要", "评论内容", "笔记标题", "点赞数", "发布时间", "笔记链接"]
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        export_rows = []
        for row in rows:
            if true_demand_only and not (row["signal_type"] == "demand" and row["real_demand_score"] >= threshold):
                continue
            export_rows.append(row)
        for index, row in enumerate(export_rows, 1):
            writer.writerow(
                {
                    "序号": index,
                    "信号类型": _signal_type_label(str(row.get("signal_type") or "")),
                    "跟进建议": _follow_up_label(row, threshold),
                    "需求评分": f"{float(row.get('real_demand_score', 0) or 0):.2f}",
                    "摘要": row.get("summary", ""),
                    "评论内容": row.get("content", ""),
                    "笔记标题": row.get("note_title", ""),
                    "点赞数": int(row.get("like_count", 0) or 0),
                    "发布时间": row.get("published_at", ""),
                    "笔记链接": row.get("note_url", ""),
                }
            )


def build_per_note_report(rows: list[dict[str, Any]], threshold: float, observe_threshold: float) -> str:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["note_id"]].append(row)
    lines: list[str] = []
    for note_id, items in grouped.items():
        items.sort(key=lambda r: (r["real_demand_score"], r["like_count"]), reverse=True)
        title = items[0].get("note_title") or note_id
        url = items[0].get("note_url") or ""
        true_demands = [r for r in items if r["signal_type"] == "demand" and r["real_demand_score"] >= threshold]
        pains = [r for r in items if r["signal_type"] == "pain"]
        complaints = [r for r in items if r["signal_type"] == "complaint"]
        observe = [r for r in items if observe_threshold <= r["real_demand_score"] < threshold]
        lines += [f"# 笔记：{title}", f"URL: {url}", f"评论信号数: {len(items)}", "", "## 真需求池"]
        if true_demands:
            lines += [f"{i}. [{r['real_demand_score']}] \"{r['content']}\" —— 点赞 {r['like_count']} · cluster {r.get('cluster_label','')}" for i, r in enumerate(true_demands[:10], 1)]
        else:
            lines.append("- 暂无")
        lines += ["", "## 痛点池"] + [f"- [{r['real_demand_score']}] {r['content']}" for r in pains[:10]]
        if not pains:
            lines.append("- 暂无")
        lines += ["", "## 吐槽池"] + [f"- [{r['real_demand_score']}] {r['content']}" for r in complaints[:10]]
        if not complaints:
            lines.append("- 暂无")
        lines += ["", "## 观察池"] + [f"- [{r['real_demand_score']}] {r['content']}" for r in observe[:10]]
        if not observe:
            lines.append("- 暂无")
        lines += ["", "---", ""]
    return "\n".join(lines).strip() + "\n"


def build_cross_notes_report(summary: dict[str, Any], top_n: int = 20) -> str:
    lines = ["# 跨笔记聚合洞察", "", f"## TOP {top_n} 高频信号"]
    for idx, row in enumerate(summary.get("top_clusters", [])[:top_n], 1):
        lines.append(f"{idx}. [{row['signal_type']}] {row['summary']} —— {row['count']} 条评论 / {row['note_count']} 篇笔记")
        for sample in row.get("samples", [])[:2]:
            lines.append(f"   - {sample}")
    lines.append("")
    return "\n".join(lines)


def render_outputs(rows: list[dict[str, Any]], raw_count: int, output_dir: Path, threshold: float, observe_threshold: float, top_clusters: list[dict[str, Any]] | None = None, metrics: dict[str, Any] | None = None, reporting: dict[str, Any] | None = None) -> dict[str, Path]:
    reporting_cfg = reporting or {}
    top_cluster_limit = int(reporting_cfg.get("top_clusters", 20))
    summary = build_signal_summary(rows, raw_count, threshold, observe_threshold, top_clusters=top_clusters, top_cluster_limit=top_cluster_limit)
    save_json(output_dir / "filtered_comment.json", rows)
    save_json(output_dir / "signal_summary.json", summary)
    if metrics is not None:
        save_json(output_dir / "funnel_metrics.json", metrics)
    write_csv(output_dir / "signal_comments.csv", rows, true_demand_only=False, threshold=threshold)
    write_csv(output_dir / "true_demand_comments.csv", rows, true_demand_only=True, threshold=threshold)
    (output_dir / "per_note_report.md").write_text(build_per_note_report(rows, threshold, observe_threshold), encoding="utf-8")
    (output_dir / "cross_notes_insights.md").write_text(build_cross_notes_report(summary, top_n=top_cluster_limit), encoding="utf-8")
    return {
        "filtered_comment_json": output_dir / "filtered_comment.json",
        "signal_summary_json": output_dir / "signal_summary.json",
        "funnel_metrics_json": output_dir / "funnel_metrics.json",
        "signal_comments_csv": output_dir / "signal_comments.csv",
        "true_demand_comments_csv": output_dir / "true_demand_comments.csv",
        "per_note_report_md": output_dir / "per_note_report.md",
        "cross_notes_insights_md": output_dir / "cross_notes_insights.md",
    }


def run_mining(input_path: Path, output_dir: Path, threshold: float = 0.6, observe_threshold: float = 0.3, enable_l2: bool = False, llm_base_url: str = "", llm_api_key: str = "", llm_model: str = "", config: dict[str, Any] | None = None) -> dict[str, Any]:
    cfg = config or {}
    signal_cfg = (cfg.get("signals") or {}) if isinstance(cfg, dict) else {}
    keyword_cfg = resolve_keyword_config(cfg)
    threshold = float(signal_cfg.get("threshold", threshold))
    observe_threshold = float(signal_cfg.get("observe_threshold", observe_threshold))
    dedupe_threshold = float(signal_cfg.get("dedupe_similarity_threshold", 0.85))
    min_length = int(signal_cfg.get("min_comment_length", 4))
    enable_l2 = bool(signal_cfg.get("enable_l2", enable_l2))
    batch_size = int(signal_cfg.get("l2_batch_size", 15))

    rows = load_rows(input_path)
    raw_count = len(rows)
    signals, l1_metrics = build_initial_signals(rows, keyword_cfg=keyword_cfg, min_length=min_length)
    deduped, dedupe_metrics = dedupe_signals(signals, threshold=dedupe_threshold)
    if enable_l2:
        deduped = apply_l2_openai(deduped, llm_base_url, llm_api_key, llm_model, batch_size=batch_size)
    scored = finalize_scores(deduped, keyword_cfg)
    scored.sort(key=lambda r: (r["real_demand_score"], r["like_count"]), reverse=True)
    funnel_metrics = {
        "raw_comment_count": raw_count,
        **l1_metrics,
        **dedupe_metrics,
        "post_l2_count": len(scored),
    }
    outputs = render_outputs(scored, raw_count, output_dir, threshold, observe_threshold, metrics=funnel_metrics)
    return {**outputs, "raw_comment_count": raw_count, "rows": scored, "keyword_cfg": keyword_cfg, "funnel_metrics": funnel_metrics}


def make_run_dir(save_dir: str, topic: str) -> Path:
    output_root = find_skill_root() / "output"
    output_root.mkdir(parents=True, exist_ok=True)
    if save_dir:
        raw_path = Path(save_dir).expanduser()
        path = raw_path.resolve() if raw_path.is_absolute() else (output_root / raw_path).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    path = output_root / f"{slugify(topic)[:40]}-{stamp}"
    path.mkdir(parents=True, exist_ok=True)
    return path
