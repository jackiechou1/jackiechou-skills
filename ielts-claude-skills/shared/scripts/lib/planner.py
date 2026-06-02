import collections
import json
import math
from datetime import date, datetime

from .events import get_error_tags
from .paths import data_path
from .profile_store import score_gaps

BASELINE = [
    ("writing", "Write or rewrite one Task 2 body paragraph.", "One paragraph using claim -> reason -> example -> result."),
    ("reading", "Analyse 5 mistakes with exact evidence lines.", "Five answers with evidence and one error tag each."),
    ("listening", "Do one short transcript review or dictation.", "Transcript notes with at least three missed signals."),
    ("vocab", "Save 5 task-based phrases.", "Five phrases with collocation, use case, and example sentence.")
]


def load_tags():
    return json.loads(data_path("error_tags.json").read_text(encoding="utf-8"))


def days_until(exam_date):
    if not exam_date:
        return None
    try:
        return (date.fromisoformat(exam_date) - date.today()).days
    except Exception:
        return None


def urgency_multiplier(profile):
    days = days_until(profile.get("exam_date") if profile else None)
    if days is None:
        return 1.0
    if days <= 21:
        return 1.35
    if days <= 60:
        return 1.15
    return 1.0


def recency_weight(index_from_end):
    return max(0.35, 1.0 - index_from_end * 0.03)


def rank_tasks(events, profile=None, max_tasks=3):
    tags_meta = load_tags()
    gaps = score_gaps(profile)
    urgency = urgency_multiplier(profile)
    scores = collections.defaultdict(float)
    counts = collections.Counter()
    recent = events[-160:]
    for pos, event in enumerate(reversed(recent)):
        w = recency_weight(pos)
        for tag in get_error_tags(event):
            meta = tags_meta.get(tag)
            if not meta:
                continue
            module = meta.get("module", "vocab")
            gap = gaps.get(module, 0.0)
            module_gap = 1.0 + min(1.5, gap)
            scores[tag] += w * meta.get("score_impact", 2) * meta.get("trainability", 2) * module_gap * urgency
            counts[tag] += 1
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[:max_tasks]
    return [(tag, priority, counts[tag], tags_meta[tag]) for tag, priority in ranked]


def allocate_minutes(total, n):
    if n <= 0:
        return []
    base = max(15, total // n)
    return [base] * n


def profile_summary(profile):
    if not profile:
        return ["Target: not configured", "Exam date: not configured", "Main gap: unknown"]
    target = profile.get("target", {})
    gaps = score_gaps(profile)
    main_gap = sorted(gaps.items(), key=lambda kv: kv[1], reverse=True)
    gap_text = ", ".join(f"{k} +{v:.1f}" for k, v in main_gap if v > 0) or "no explicit score gap"
    return [
        f"Target: Overall {target.get('overall', 'unknown')}, Writing {target.get('writing', 'unknown')}, Speaking {target.get('speaking', 'unknown')}",
        f"Exam date: {profile.get('exam_date') or 'not configured'}",
        f"Main gap: {gap_text}"
    ]


def today_plan(events, profile=None, minutes=90, max_tasks=3):
    lines = ["# Today's IELTS Plan", ""]
    lines.extend(profile_summary(profile))
    lines.append("")
    lines.append(f"Total time: {minutes} minutes")
    ranked = rank_tasks(events, profile, max_tasks=max_tasks)
    if not ranked:
        lines.append("")
        lines.append("Not enough saved error data yet. Use this baseline plan:")
        mins = allocate_minutes(minutes, len(BASELINE))
        for i, ((module, task, success), m) in enumerate(zip(BASELINE, mins), 1):
            lines.append(f"{i}. {module.title()} - {task} ({m} min)")
            lines.append("   Reason: fewer than 3 analysable IELTS_EVENT records are available.")
            lines.append(f"   Success criteria: {success}")
        return "\n".join(lines)
    mins = allocate_minutes(minutes, len(ranked))
    for i, ((tag, priority, count, meta), m) in enumerate(zip(ranked, mins), 1):
        lines.append("")
        lines.append(f"{i}. {meta['module'].title()} - {meta['training_action']} ({m} min)")
        lines.append(f"   Reason: {tag} appeared {count} time(s) recently; priority score {priority:.1f}.")
        lines.append(f"   Success criteria: {meta['success_criteria']}")
    lines.append("")
    lines.append("## Minimum success criteria")
    lines.append("- Produce one concrete output: rewritten paragraph, analysed questions, transcript notes, or vocab cards.")
    lines.append("- Save or output the result as an IELTS_EVENT v4.1 so the next plan can improve.")
    return "\n".join(lines)


def week_plan(events, profile=None, hours=10):
    minutes = int(hours * 60)
    return today_plan(events, profile, minutes=minutes, max_tasks=5).replace("# Today's IELTS Plan", "# This Week's IELTS Plan")


def gap_report(profile=None):
    lines = ["# IELTS Target Gap"]
    if not profile:
        lines.append("\nNo learner profile found. Run `profile.py init` first.")
        return "\n".join(lines)
    lines.append("")
    for line in profile_summary(profile):
        lines.append(f"- {line}")
    return "\n".join(lines)
