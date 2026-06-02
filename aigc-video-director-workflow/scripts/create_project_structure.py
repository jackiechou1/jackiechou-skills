#!/usr/bin/env python3
"""Create a complete AIGC video director workflow project structure."""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "assets" / "templates"

DIRECTORIES = [
    "00_brief/raw_video",
    "01_reference_analysis/extracted_frames",
    "01_reference_analysis/key_reference_selects/character",
    "01_reference_analysis/key_reference_selects/scene",
    "01_reference_analysis/key_reference_selects/composition",
    "01_reference_analysis/key_reference_selects/lighting",
    "01_reference_analysis/key_reference_selects/color",
    "01_reference_analysis/key_reference_selects/motion",
    "02_asset_bible/characters",
    "02_asset_bible/scenes",
    "03_storyboard/keyframes",
    "04_manual_generation/outputs",
    "04_manual_generation/selects",
]

TEMPLATE_MAP = {
    "project_meta.md": "00_brief/project_meta.md",
    "video_content_breakdown.md": "00_brief/video_content_breakdown.md",
    "story_logline.md": "00_brief/story_logline.md",
    "story_structure.md": "00_brief/story_structure.md",
    "character.md": "00_brief/character.md",
    "character_design.md": "00_brief/character_design.md",
    "world_notes.md": "00_brief/world_notes.md",
    "image_content_breakdown.md": "01_reference_analysis/image_content_breakdown.md",
    "aesthetic_rules.md": "01_reference_analysis/aesthetic_rules.md",
    "style_rules.md": "02_asset_bible/style_rules.md",
    "character_asset.md": "02_asset_bible/characters/CH_001_template.md",
    "scene_asset.md": "02_asset_bible/scenes/SC_001_template.md",
    "review_notes.md": "04_manual_generation/review_notes.md",
}


def copy_template(template_name: str, dest: Path, overwrite: bool) -> None:
    src = TEMPLATE_DIR / template_name
    if not src.exists():
        raise FileNotFoundError(f"missing template: {src}")
    if dest.exists() and not overwrite:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)


def create_structure(project_dir: Path, overwrite: bool = False) -> None:
    project_dir.mkdir(parents=True, exist_ok=True)
    for rel in DIRECTORIES:
        path = project_dir / rel
        path.mkdir(parents=True, exist_ok=True)
        gitkeep = path / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.write_text("", encoding="utf-8")
    for template, rel_dest in TEMPLATE_MAP.items():
        copy_template(template, project_dir / rel_dest, overwrite)

    # Create workbook templates.
    import create_xlsx_templates
    create_xlsx_templates.create_all(project_dir)


def main() -> None:
    parser = argparse.ArgumentParser(description="Create an AIGC video director workflow project.")
    parser.add_argument("project_dir", help="Target project directory")
    parser.add_argument("--overwrite", action="store_true", help="Overwrite existing md templates and xlsx files")
    args = parser.parse_args()
    project_dir = Path(args.project_dir).expanduser().resolve()
    create_structure(project_dir, overwrite=args.overwrite)
    print(f"created project: {project_dir}")


if __name__ == "__main__":
    main()
