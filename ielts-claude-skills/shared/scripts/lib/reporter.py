import collections

from .events import get_error_tags, score_signal


def module_counts(events):
    return collections.Counter(e.get("module", "unknown") for e in events)


def tag_counts(events):
    return collections.Counter(tag for e in events for tag in get_error_tags(e))


def summary(events, limit=200):
    recent = events[-limit:]
    lines = ["# IELTS Learning Summary", "", f"Total records: {len(events)}"]
    if not events:
        lines.append("\nNo records yet. Save one IELTS_EVENT from writing, reading, listening, speaking, or vocab work.")
        return "\n".join(lines)
    lines.append("\n## Records by module")
    for module, count in module_counts(recent).most_common():
        lines.append(f"- {module}: {count}")
    lines.append("\n## Highest-frequency error tags")
    tags = tag_counts(recent)
    if tags:
        for tag, count in tags.most_common(10):
            lines.append(f"- {tag}: {count}")
    else:
        lines.append("- No error tags recorded yet.")
    lines.append("\n## Recent score signals")
    shown = 0
    for event in reversed(recent):
        sig = score_signal(event)
        if sig:
            lines.append(f"- {event.get('module', 'unknown')}: {sig}")
            shown += 1
        if shown >= 5:
            break
    if shown == 0:
        lines.append("- No score signals recorded yet.")
    return "\n".join(lines)


def dashboard(events, profile=None):
    lines = ["# IELTS Dashboard", ""]
    if profile:
        lines.append("## Profile")
        lines.append(f"- Exam type: {profile.get('exam_type', 'unknown')}")
        lines.append(f"- Target overall: {profile.get('target', {}).get('overall', 'unknown')}")
        lines.append(f"- Exam date: {profile.get('exam_date') or 'not configured'}")
        lines.append("")
    lines.append("## Activity")
    counts = module_counts(events)
    if counts:
        for module, count in counts.most_common():
            lines.append(f"- {module}: {count}")
    else:
        lines.append("- No events yet.")
    lines.append("\n## Top blockers")
    tags = tag_counts(events)
    if tags:
        for i, (tag, count) in enumerate(tags.most_common(8), 1):
            lines.append(f"{i}. {tag} - {count} records")
    else:
        lines.append("- No blockers recorded yet.")
    lines.append("\n## This week's focus")
    for i, (tag, _) in enumerate(tags.most_common(3), 1):
        lines.append(f"{i}. Repair {tag}")
    if not tags:
        lines.append("1. Save at least one IELTS_EVENT per module you practise.")
    return "\n".join(lines)


def weekly(events, profile=None):
    return dashboard(events[-80:], profile).replace("# IELTS Dashboard", "# IELTS Weekly Report")
