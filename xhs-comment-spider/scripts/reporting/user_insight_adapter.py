#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any

from scripts.shared._common import load_json, normalize_text

TRUE_DEMAND_THRESHOLD = 0.6
OBSERVE_THRESHOLD = 0.3

SEGMENT_RULES = [
    ("转行求职型", ["面试", "转行", "路线图", "0基础", "求职"]),
    ("宝妈副业型", ["宝妈", "带娃", "副业", "晚上学", "碎片时间"]),
    ("新手入门型", ["新手", "入门", "小白", "不会", "求教程"]),
    ("效率工具型", ["Mac", "接口", "工具", "播客", "效率", "app"]),
    ("价格敏感型", ["预算", "多少钱", "便宜", "性价比", "付费也行"]),
    ("存量受挫型", ["难用", "坑", "客服", "后悔", "无语", "崩溃"]),
]

SCENE_RULES = [
    ("通勤碎片时间", ["通勤", "路上", "20分钟"]),
    ("晚间学习", ["晚上", "下班", "下周面试"]),
    ("家庭照护切片", ["带娃", "宝妈", "碎片时间"]),
    ("工作效率补位", ["Mac", "工具", "接口", "文档"]),
    ("转行准备", ["面试", "路线图", "0基础"]),
]

VALUE_LAYER_RULES = [
    ("🔴 社会性价值层", ["圈子", "身份", "面子", "证明自己", "被看见"]),
    ("🟠 情感性价值层", ["焦虑", "崩溃", "安心", "放心", "愉悦", "被理解", "无语", "烦"]),
    ("🟡 功能性价值层", ["教程", "路线图", "推荐", "适合", "怎么", "工具", "效率", "价格", "预算"]),
    ("🟢 生理性价值层", ["安全", "健康", "舒服", "续命", "睡眠"]),
]

JOURNEY_RULES = [
    ("认知", ["有没有", "推荐", "种草", "看到", "刷到"]),
    ("考虑", ["值不值得", "哪个好", "预算", "推荐", "怎么选", "路线图"]),
    ("使用", ["难用", "更新后", "不会", "卡住", "坚持不下来"]),
    ("留存", ["继续用", "复购", "越来越难用", "客服", "后悔"]),
]


def _pick_label(text: str, rules: list[tuple[str, list[str]]], default: str) -> str:
    for label, tokens in rules:
        if any(token in text for token in tokens):
            return label
    return default


def _top_quotes(rows: list[dict[str, Any]], limit: int = 3) -> list[dict[str, Any]]:
    ranked = sorted(rows, key=lambda row: (float(row.get("real_demand_score", 0)), int(row.get("like_count", 0))), reverse=True)
    return ranked[:limit]


def derive_segments(filtered: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, dict[str, Any]] = defaultdict(
        lambda: {"count": 0, "rows": [], "scenes": Counter(), "needs": Counter(), "pains": Counter(), "complaints": Counter()}
    )
    for row in filtered:
        text = normalize_text(row.get("content") or "")
        note_text = normalize_text(row.get("note_title") or "")
        merged = f"{text} {note_text}"
        label = _pick_label(merged, SEGMENT_RULES, "未分类机会人群")
        scene = _pick_label(merged, SCENE_RULES, "通用线上场景")
        entry = groups[label]
        entry["count"] += 1
        entry["rows"].append(row)
        entry["scenes"][scene] += 1
        if row.get("signal_type") == "demand":
            entry["needs"][normalize_text(row.get("summary") or "需求")] += 1
        elif row.get("signal_type") == "pain":
            entry["pains"][normalize_text(row.get("summary") or "痛点")] += 1
        else:
            entry["complaints"][normalize_text(row.get("summary") or "吐槽")] += 1
    results = []
    for label, entry in groups.items():
        results.append(
            {
                "label": label,
                "count": entry["count"],
                "share": 0.0,
                "top_scene": entry["scenes"].most_common(1)[0][0] if entry["scenes"] else "通用线上场景",
                "core_need": entry["needs"].most_common(1)[0][0] if entry["needs"] else "【数据不足】",
                "core_pain": entry["pains"].most_common(1)[0][0] if entry["pains"] else "【数据不足】",
                "core_complaint": entry["complaints"].most_common(1)[0][0] if entry["complaints"] else "【数据不足】",
                "quotes": _top_quotes(entry["rows"], limit=3),
            }
        )
    total = sum(item["count"] for item in results) or 1
    for item in results:
        item["share"] = round(item["count"] / total, 4)
    results.sort(key=lambda item: item["count"], reverse=True)
    return results


def value_layer(row: dict[str, Any]) -> str:
    text = normalize_text(row.get("content") or "")
    return _pick_label(text, VALUE_LAYER_RULES, "🟡 功能性价值层")


def journey_stage(row: dict[str, Any]) -> str:
    text = normalize_text(row.get("content") or "")
    return _pick_label(text, JOURNEY_RULES, "考虑")


def _quote_line(row: dict[str, Any]) -> str:
    url = row.get("note_url") or ""
    title = row.get("note_title") or row.get("note_id") or "笔记"
    return f'"{normalize_text(row.get("content") or "")}" — {title} ({url})'


def build_persona_report(topic: str, segments: list[dict[str, Any]]) -> str:
    lines = [f"# 人群画像报告：{topic}", "", "### 🗺️ 人群地图总览", "", "| 维度 | 画像 |", "|------|------|"]
    for item in segments[:5]:
        lines.append(
            f"| {item['label']} | 占比约 {item['share']*100:.1f}% · 高频场景 {item['top_scene']} · 核心需求 {item['core_need']} |"
        )
    lines += ["", "## 单类画像", ""]
    for index, item in enumerate(segments[:5], 1):
        quote = item["quotes"][0] if item["quotes"] else {}
        lines += [
            f"### 🧑 人群 {index}：{item['label']}",
            f"**一句话描述**：高频出现在 {item['top_scene']}，通常围绕「{item['core_need']}」表达需求，同时伴随「{item['core_pain']}」或「{item['core_complaint']}」。",
            "",
            "#### 千机塔 8 层（压缩版）",
            "",
            "| 层级 | 维度 | 内容 |",
            "|------|------|------|",
            f"| 1 | 自然属性 | 【数据不足】从评论推测为与 {item['top_scene']} 相关的使用者 |",
            f"| 2 | 社会属性 | 典型场景：{item['top_scene']} |",
            f"| 3 | 消费模式 | 关注 {item['core_need']}，对价格/时间成本敏感 |",
            f"| 4 | 行为场景 | {item['top_scene']} |",
            f"| 5 | 生活方式 | 更倾向在碎片时间解决问题，避免高学习或迁移成本 |",
            f"| 6 | 此刻情绪 | {item['core_pain']} |",
            f"| 7 | 长期情感 | 希望更稳定、更省心、更能掌控结果 |",
            f"| 8 | 价值观 | 看重效率、确定性和被真实理解 |",
            "",
            "#### 证据支撑",
            f"- {_quote_line(quote) if quote else '【数据不足】'}",
            "",
        ]
    return "\n".join(lines).strip() + "\n"


def build_insight_canvas_report(
    topic: str,
    filtered: list[dict[str, Any]],
    summary: dict[str, Any],
    segments: list[dict[str, Any]],
    candidate_notes: dict[str, Any],
) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    demand_rows = [row for row in filtered if row.get("signal_type") == "demand"]
    pain_rows = [row for row in filtered if row.get("signal_type") == "pain"]
    complaint_rows = [row for row in filtered if row.get("signal_type") == "complaint"]
    true_demands = [row for row in demand_rows if float(row.get("real_demand_score", 0)) >= TRUE_DEMAND_THRESHOLD]
    top_true_demand_summary = true_demands[0].get("summary", "【数据不足】") if true_demands else "【数据不足】"
    top_pain_summary = pain_rows[0].get("summary", "【数据不足】") if pain_rows else "【数据不足】"
    top_complaint_summary = complaint_rows[0].get("summary", "【数据不足】") if complaint_rows else "【数据不足】"
    top_pain_or_complaint_summary = (
        pain_rows[0].get("summary")
        if pain_rows
        else complaint_rows[0].get("summary")
        if complaint_rows
        else "【数据不足】"
    )
    top_clusters = summary.get("top_clusters") or []
    top_cluster_summary = top_clusters[0].get("summary", "【数据不足】") if top_clusters else "【数据不足】"

    layer_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    journey_groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in filtered:
        layer_groups[value_layer(row)].append(row)
        journey_groups[journey_stage(row)].append(row)

    lines = [
        f"# 小红书用户洞察: {topic}",
        "",
        f"> 生成时间：{today}",
        f"> 数据源：{summary.get('raw_comment_count', 0)} 条评论，来自 {candidate_notes.get('total_notes', 0) or len({r.get('note_id') for r in filtered})} 篇笔记",
        f"> 查询类型：{candidate_notes.get('query_type', 'research')}",
        "> 输出深度：deep",
        "> 交付对象：产品 / 运营 / 选题",
        "",
        "---",
        "",
        "## 📌 小结（Executive Summary）",
        "",
        "**最关键 3 条发现**：",
        f"1. 真需求信号主要集中在「{segments[0]['label']}」等人群，且最常见的场景是 {segments[0]['top_scene']}。" if segments else "1. 【数据不足】",
        f"2. 高频真需求集中在「{true_demands[0].get('summary','【数据不足】')}」附近，说明用户更在意可执行、可对比、低试错成本的方案。" if true_demands else "2. 【数据不足】",
        f"3. 主要负面反馈落在「{top_complaint_summary}」与「{top_pain_summary}」两端：一端是工具/产品难用，另一端是学习与坚持成本过高。" if complaint_rows or pain_rows else "3. 【数据不足】",
        "",
        "**最紧迫 1 条业务动作**：",
        f"优先围绕「{top_true_demand_summary}」做一条可立即验证的内容/产品承接路径，并在 landing 内容中正面回应「{top_pain_or_complaint_summary}」。",
        "",
        "## 一、用户细分（User Segments）",
        "",
    ]
    for item in segments[:5]:
        quote = item["quotes"][0] if item["quotes"] else {}
        lines += [
            f"### 细分：{item['label']}",
            f"- **占比**：约 {item['share']*100:.1f}%",
            f"- **高频场景**：{item['top_scene']}",
            f"- **核心需求**：{item['core_need']}",
            f"- **核心痛点/吐槽**：{item['core_pain']} / {item['core_complaint']}",
            f"- **代表原话**：{_quote_line(quote) if quote else '【数据不足】'}",
            f"- **是否机会人群**：{'是' if item['count'] >= 2 else '观察'}，理由：场景集中且需求可复用。",
            "",
        ]
    lines += ["### 【机会人群】识别"]
    if segments:
        top_segment = segments[0]
        lines += [
            f"- **候选**：{top_segment['label']}",
            f"- **证据**：评论占比约 {top_segment['share']*100:.1f}%；高频场景为 {top_segment['top_scene']}；核心需求为 {top_segment['core_need']}。",
            f"- **建议动作**：优先为该人群设计一条从内容到承接页的短链路，先解决 {top_segment['core_pain']}。",
            "",
        ]
    else:
        lines += ["- 【数据不足】", ""]

    lines += ["## 二、用户核心需求（Core Needs）— 按顾客价值金字塔", ""]
    for layer in ["🔴 社会性价值层", "🟠 情感性价值层", "🟡 功能性价值层", "🟢 生理性价值层"]:
        rows = sorted(layer_groups.get(layer, []), key=lambda row: float(row.get("real_demand_score", 0)), reverse=True)[:5]
        lines += [layer, "| 需求 | 真需求评分 | 代表原话 | 来源 |", "|------|-----------|----------|------|"]
        if rows:
            for row in rows:
                lines.append(
                    f"| {row.get('summary','')} | {row.get('real_demand_score', 0)} | {normalize_text(row.get('content',''))[:40]} | {row.get('note_url','')} |"
                )
        else:
            lines.append("| 【数据不足】 | - | - | - |")
        lines.append("")

    lines += ["### 💎 未被满足需求 TOP 5", "", "| # | 需求描述 | 频次 | 真需求分 | 紧迫度 | 代表原话 | 来源 |", "|---|---------|------|---------|--------|---------|------|"]
    cluster_counter = Counter(row.get("cluster_id") for row in true_demands)
    added = 0
    for row in sorted(true_demands, key=lambda r: (float(r.get("real_demand_score", 0)), cluster_counter[r.get("cluster_id")]), reverse=True):
        if added >= 5:
            break
        added += 1
        lines.append(
            f"| {added} | {row.get('summary','')} | {cluster_counter[row.get('cluster_id')]} | {row.get('real_demand_score',0)} | {row.get('demand_detail',{}).get('urgency','low') if isinstance(row.get('demand_detail'), dict) else 'low'} | {normalize_text(row.get('content',''))[:36]} | {row.get('note_url','')} |"
        )
    if added == 0:
        lines.append("| 1 | 【数据不足】 | - | - | - | - | - |")
    lines += ["", "### 🎭 穿透分析（表层 → 真实层）", "", "| 用户说 | 表层（功能） | 真实层（情感/社会） |", "|--------|-------------|---------------------|"]
    for row in _top_quotes(true_demands or demand_rows, limit=3):
        lines.append(
            f"| {normalize_text(row.get('content',''))[:40]} | {row.get('summary','')} | 更想获得确定性、降低试错和被理解感 |"
        )
    if not (true_demands or demand_rows):
        lines.append("| 【数据不足】 | - | - |")
    lines.append("")

    lines += ["## 三、用户旅程（User Journey）", "", "| 阶段 | 关键触点 | 高频痛点 | 情感极性 | 代表原话 | 来源 |", "|------|---------|---------|---------|---------|------|"]
    for stage in ["认知", "考虑", "使用", "留存"]:
        rows = sorted(journey_groups.get(stage, []), key=lambda row: float(row.get("real_demand_score", 0)), reverse=True)
        if rows:
            row = rows[0]
            polarity = "🔴负面" if row.get("signal_type") in {"pain", "complaint"} else "🟡中性"
            lines.append(
                f"| {stage} | 小红书笔记/评论区 | {row.get('summary','')} | {polarity} | {normalize_text(row.get('content',''))[:36]} | {row.get('note_url','')} |"
            )
        else:
            lines.append(f"| {stage} | 【数据不足】 | - | - | - | - |")
    lines += ["", "**关键卡点阶段**：使用/考虑阶段。因为大量信号指向工具选择、学习路径与使用摩擦。", ""]

    lines += ["## 四、用户生命周期（User Lifecycle）", "", "| 阶段 | 特征 | 核心挑战 | 转化策略建议 |", "|------|------|---------|-------------|", "| 获客期 | 对主题有兴趣但缺少判断标准 | 信息过载、缺少可信入口 | 用对比型内容降低首屏理解成本 |", "| 激活期 | 开始尝试工具/课程/方法 | 上手难、第一步太复杂 | 设计 1 页路线图 + 低门槛第一步 |", "| 留存期 | 已经在用，但频繁遇到阻塞 | 难坚持、体验波动 | 用连续反馈和阶段性成果强化继续使用理由 |", "| 流失期 | 受挫后转向其他方案 | 难用、客服差、承诺落空 | 做流失原因回收和负面点优先修复 |", ""]

    lines += ["## 五、用户价值（User Value)", "", "### 5.1 顾客价值金字塔分层（评论代理版）", f"- 真需求评论：{len(true_demands)} 条", f"- 痛点评论：{len(pain_rows)} 条", f"- 吐槽评论：{len(complaint_rows)} 条", "", "### 5.2 商业化建议", "- 先把高频真需求做成承接页、选题或功能优先级，再用痛点/吐槽做反证验证。", ""]

    lines += ["## 六、洞察活动三层漏斗结论", "", "### 宏观层（市场/竞品/行业)", f"- 评论中反复出现 {top_cluster_summary} 等主题，说明用户在这个赛道更在意决策确定性与试错成本。", "", "### 中观层（用户画像/行为路径/生命周期)", f"- 目前最值得重点看的画像是 {segments[0]['label'] if segments else '【数据不足】'}。", "", "### 微观层（场景痛点/情感动机/实时反馈)", "- 典型实时反馈集中在‘怎么办/不会/太难用/求推荐’。", ""]

    lines += ["## 七、三级推动动作清单", "", "| 级别 | 核心发现 | 推动动作 | 负责方 | 时间窗 | 预期影响 |", "|------|---------|---------|--------|-------|---------|"]
    action_rows = [
        ("直接推动", true_demands[0].get("summary", "【数据不足】") if true_demands else "【数据不足】", "上线一页式承接内容，解决最强真需求", "产品/内容", "本周", "提升首轮转化与收藏"),
        ("间接推动", pain_rows[0].get("summary", "【数据不足】") if pain_rows else "【数据不足】", "把高频痛点写进 FAQ、对比文案和 onboarding", "运营", "本月", "降低犹豫和流失"),
        ("长期推动", complaint_rows[0].get("summary", "【数据不足】") if complaint_rows else "【数据不足】", "建立持续监控看板，按 cluster 跟踪评论变化", "用研", "季度", "形成稳定 VOC 资产"),
    ]
    for level, finding, action, owner, window, impact in action_rows:
        lines.append(f"| {level} | {finding} | {action} | {owner} | {window} | {impact} |")
    lines += ["", "## 八、数据偏差与局限性声明", "", f"- **样本量**：{summary.get('raw_comment_count', 0)} 条评论", "- **来源偏差**：当前主要来自小红书公开评论，存在平台调性和发言者偏差。", "- **需要补充的数据**：建议后续补充客服工单、访谈或更多赛道帖子。", "", "## 九、本周可执行的 3 个动作 🚀", "", f"1. 先围绕「{true_demands[0].get('summary','【数据不足】') if true_demands else '【数据不足】'}」做一条 landing 或选题。", f"2. 把「{pain_rows[0].get('summary','【数据不足】') if pain_rows else '【数据不足】'}」写进 FAQ / 内容脚本。", f"3. 对「{complaint_rows[0].get('summary','【数据不足】') if complaint_rows else '【数据不足】'}」建立一个负面证据回收表。", ""]
    return "\n".join(lines).strip() + "\n"


def build_handoff_checklist(topic: str, segments: list[dict[str, Any]]) -> str:
    lines = [f"# 人群交接清单\n\n【品类】：{topic}\n【生成时间】：{datetime.now().strftime('%Y-%m-%d')}\n【数据依据】：评论洞察\n\n---\n\n## 人群清单\n"]
    for item in segments[:3]:
        lines += [
            f"### · {item['label']}",
            "",
            "| 要素 | 内容 |",
            "|------|------|",
            f"| **身份** | 高频出现在 {item['top_scene']} 的目标用户 |",
            f"| **核心动机** | 想解决 {item['core_need']} |",
            f"| **关键情绪** | {item['core_pain']} |",
            f"| **最大购买障碍** | {item['core_complaint']} |",
            "",
        ]
    lines += ["## 优先级建议", "", "| 人群 | 优先级 | 理由 |", "|------|--------|------|"]
    for index, item in enumerate(segments[:3]):
        priority = "★★★★★" if index == 0 else "★★★★" if index == 1 else "★★★"
        lines.append(f"| {item['label']} | {priority} | 场景清晰、需求可复用、可快速做内容或产品验证 |")
    lines.append("")
    return "\n".join(lines).strip() + "\n"


def build_full_pipeline_report(topic: str, persona_report: str, insight_report: str, handoff: str) -> str:
    lines = [
        f"# 完整调研报告：{topic}",
        "",
        "## Part 1: 执行摘要（Executive Summary）",
        "- 见下方 Insight Canvas 与机会人群结论。",
        "",
        "## Part 2: 人群拆解（Mode A 输出）",
        persona_report.strip(),
        "",
        "## Part 3: 人群画像深度分析（Mode B 输出）",
        insight_report.strip(),
        "",
        "## Part 4: 交接清单",
        handoff.strip(),
        "",
        "## Part 5: 本周可执行的 3 个动作",
        "- 从 user_insight_report.md 的第九部分直接执行。",
        "",
    ]
    return "\n".join(lines).strip() + "\n"


def generate_user_insight_bundle(run_dir: Path, topic: str = "") -> dict[str, str]:
    filtered = load_json(run_dir / "filtered_comment.json", default=[]) or []
    summary = load_json(run_dir / "signal_summary.json", default={}) or {}
    candidate_notes = load_json(run_dir / "candidate_notes.json", default={}) or {}
    topic = topic or normalize_text(candidate_notes.get("topic") or run_dir.name)
    segments = derive_segments(filtered)
    persona_report = build_persona_report(topic, segments)
    insight_report = build_insight_canvas_report(topic, filtered, summary, segments, candidate_notes)
    handoff = build_handoff_checklist(topic, segments)
    full_report = build_full_pipeline_report(topic, persona_report, insight_report, handoff)

    persona_path = run_dir / "persona_report.md"
    insight_path = run_dir / "user_insight_report.md"
    handoff_path = run_dir / "handoff_checklist.md"
    full_path = run_dir / "final-user-insight-report.md"

    persona_path.write_text(persona_report, encoding="utf-8")
    insight_path.write_text(insight_report, encoding="utf-8")
    handoff_path.write_text(handoff, encoding="utf-8")
    full_path.write_text(full_report, encoding="utf-8")

    return {
        "persona_report_md": str(persona_path),
        "user_insight_report_md": str(insight_path),
        "handoff_checklist_md": str(handoff_path),
        "final_user_insight_report_md": str(full_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Render user-insight style reports from mined XHS comment signals")
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--topic", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = generate_user_insight_bundle(Path(args.run_dir).expanduser().resolve(), topic=args.topic)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for key, value in result.items():
            print(f"{key}: {value}")


if __name__ == "__main__":
    main()
