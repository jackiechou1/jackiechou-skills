#!/usr/bin/env python3
"""Validate an AIGC video director workflow project."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Tuple

try:
    from openpyxl import load_workbook
except ImportError as exc:
    raise SystemExit("openpyxl is required to validate xlsx templates") from exc

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "assets" / "spreadsheet_templates"

REQUIRED_DIRS = [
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

REQUIRED_FILES = [
    "00_brief/project_meta.md",
    "00_brief/video_content_breakdown.md",
    "00_brief/story_logline.md",
    "00_brief/story_structure.md",
    "00_brief/character.md",
    "00_brief/character_design.md",
    "00_brief/world_notes.md",
    "01_reference_analysis/frame_tags.xlsx",
    "01_reference_analysis/image_content_breakdown.md",
    "01_reference_analysis/aesthetic_rules.md",
    "02_asset_bible/style_rules.md",
    "03_storyboard/shot_list.xlsx",
    "04_manual_generation/gen_log.xlsx",
    "04_manual_generation/review_notes.md",
]

WORKBOOKS = {
    "01_reference_analysis/frame_tags.xlsx": "frame_tags_schema.json",
    "03_storyboard/shot_list.xlsx": "shot_list_schema.json",
    "04_manual_generation/gen_log.xlsx": "gen_log_schema.json",
}

ID_PATTERNS = {
    "shot_id": re.compile(r"^SH_\d{3}$"),
    "gen_id": re.compile(r"^GEN_\d{3}$"),
    "frame_id": re.compile(r"^REF(_[A-Z]+)?_\d{3}.*$|^REF_\d{3}$"),
}


def load_schema(name: str) -> Dict:
    with (SCHEMA_DIR / name).open("r", encoding="utf-8") as f:
        return json.load(f)


def check_dirs(project_dir: Path) -> List[str]:
    issues = []
    for rel in REQUIRED_DIRS:
        if not (project_dir / rel).is_dir():
            issues.append(f"missing directory: {rel}")
    return issues


def check_files(project_dir: Path) -> List[str]:
    issues = []
    for rel in REQUIRED_FILES:
        if not (project_dir / rel).exists():
            issues.append(f"missing file: {rel}")
    return issues


def row_values(ws, row: int) -> List[str]:
    return [str(c.value).strip() if c.value is not None else "" for c in ws[row]]


def check_workbook(project_dir: Path, rel: str, schema_name: str) -> List[str]:
    issues = []
    path = project_dir / rel
    if not path.exists():
        return [f"missing workbook: {rel}"]
    schema = load_schema(schema_name)
    try:
        wb = load_workbook(path, data_only=False)
    except Exception as exc:
        return [f"cannot open workbook {rel}: {exc}"]
    for sheet_name, sheet_def in schema["sheets"].items():
        if sheet_name not in wb.sheetnames:
            issues.append(f"{rel}: missing sheet {sheet_name}")
            continue
        ws = wb[sheet_name]
        expected = sheet_def.get("headers", [])
        actual = row_values(ws, 1)[: len(expected)]
        if actual != expected:
            issues.append(f"{rel}/{sheet_name}: header mismatch. expected {expected}, got {actual}")
    return issues


def collect_column(ws, header: str) -> Tuple[int, List[str]]:
    headers = row_values(ws, 1)
    if header not in headers:
        return -1, []
    col = headers.index(header) + 1
    values = []
    for r in range(2, ws.max_row + 1):
        value = ws.cell(r, col).value
        if value is not None and str(value).strip():
            values.append(str(value).strip())
    return col, values


def check_ids(project_dir: Path) -> List[str]:
    issues = []
    shot_path = project_dir / "03_storyboard/shot_list.xlsx"
    gen_path = project_dir / "04_manual_generation/gen_log.xlsx"
    frame_path = project_dir / "01_reference_analysis/frame_tags.xlsx"
    shot_ids = set()

    if shot_path.exists():
        wb = load_workbook(shot_path, data_only=True)
        if "shots" in wb.sheetnames:
            _, values = collect_column(wb["shots"], "shot_id")
            seen = set()
            for v in values:
                if not ID_PATTERNS["shot_id"].match(v):
                    issues.append(f"invalid shot_id: {v}")
                if v in seen:
                    issues.append(f"duplicate shot_id: {v}")
                seen.add(v)
            shot_ids = seen

    if gen_path.exists():
        wb = load_workbook(gen_path, data_only=True)
        if "generations" in wb.sheetnames:
            _, gen_ids = collect_column(wb["generations"], "gen_id")
            for v in gen_ids:
                if not ID_PATTERNS["gen_id"].match(v):
                    issues.append(f"invalid gen_id: {v}")
            _, gen_shots = collect_column(wb["generations"], "shot_id")
            if shot_ids:
                for v in gen_shots:
                    if v and v not in shot_ids:
                        issues.append(f"gen_log references unknown shot_id: {v}")

    if frame_path.exists():
        wb = load_workbook(frame_path, data_only=True)
        if "frames" in wb.sheetnames:
            _, frame_ids = collect_column(wb["frames"], "frame_id")
            for v in frame_ids:
                if not ID_PATTERNS["frame_id"].match(v):
                    issues.append(f"invalid frame_id: {v}")

    return issues


def write_report(project_dir: Path, issues: List[str]) -> Path:
    report = project_dir / "validation_report.md"
    if issues:
        body = ["# Validation Report", "", "## Status", "failed", "", "## Issues"]
        body += [f"- {issue}" for issue in issues]
    else:
        body = ["# Validation Report", "", "## Status", "passed", "", "项目结构、必填文件和核心表格结构检查通过。"]
    report.write_text("\n".join(body) + "\n", encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate an AIGC video director workflow project.")
    parser.add_argument("project_dir", help="Project directory to validate")
    args = parser.parse_args()
    project_dir = Path(args.project_dir).expanduser().resolve()
    issues: List[str] = []
    issues += check_dirs(project_dir)
    issues += check_files(project_dir)
    for rel, schema in WORKBOOKS.items():
        issues += check_workbook(project_dir, rel, schema)
    issues += check_ids(project_dir)
    report = write_report(project_dir, issues)
    print(report)
    if issues:
        for issue in issues:
            print(f"ERROR: {issue}")
        raise SystemExit(1)
    print("validation passed")


if __name__ == "__main__":
    main()
