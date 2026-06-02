#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

TEMPLATE = """## Shot {shot_id}: {title}
Purpose:
{purpose}

Shot type:
{shot_type}

Subject and action:
{subject_action}

Environment:
{environment}

Camera and movement:
{camera}

Light and color:
{light_color}

Texture and material:
{texture}

Style and references:
{style}

Duration and format:
- target duration: {duration}s
- aspect ratio: 16:9
- cadence: {cadence}
- continuity anchor: {continuity}
- audio cue: {audio}
- negative prompt: {negative}
- retry note: {retry}
"""


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: expand_prompts.py <storyboard.csv> <output.md>")
        return 1
    storyboard = Path(sys.argv[1])
    output = Path(sys.argv[2])
    if not storyboard.exists():
        print(f"Missing storyboard: {storyboard}")
        return 1

    rows = []
    with storyboard.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=1):
            shot_id = row.get("shot_id") or f"S{i:02d}"
            title = row.get("shot_title") or row.get("purpose") or f"shot {i}"
            purpose = row.get("purpose") or "advance the narrative"
            shot_type = row.get("shot_type") or "primary narrative"
            duration = row.get("duration") or row.get("duration_sec") or "5"
            cadence = row.get("cadence") or "medium"
            rows.append(
                TEMPLATE.format(
                    shot_id=shot_id,
                    title=title,
                    purpose=purpose,
                    shot_type=shot_type,
                    subject_action=row.get("subject_action") or row.get("visual") or "[fill subject and action]",
                    environment=row.get("environment") or row.get("scene") or "[fill environment]",
                    camera=row.get("camera") or row.get("camera_move") or "[fill camera and movement]",
                    light_color=row.get("light_color") or "[fill light and color]",
                    texture=row.get("texture") or "[fill texture and material]",
                    style=row.get("style") or "[fill style and references]",
                    duration=duration,
                    cadence=cadence,
                    continuity=row.get("continuity") or "standalone",
                    audio=row.get("audio") or "none",
                    negative=row.get("negative_prompt") or "deformed anatomy, flicker, unstable background, unreadable subject, wrong era details",
                    retry=row.get("retry_note") or "simplify-subject-count",
                )
            )
    output.write_text("# Prompt Pack\n\n" + "\n".join(rows), encoding="utf-8")
    print(f"Wrote {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
