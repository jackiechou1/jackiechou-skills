#!/usr/bin/env python3
"""Create xlsx templates for an AIGC video director workflow project."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict, List

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError as exc:
    raise SystemExit("openpyxl is required to create xlsx templates") from exc

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "assets" / "spreadsheet_templates"

DESTINATIONS = {
    "frame_tags_schema.json": Path("01_reference_analysis/frame_tags.xlsx"),
    "shot_list_schema.json": Path("03_storyboard/shot_list.xlsx"),
    "gen_log_schema.json": Path("04_manual_generation/gen_log.xlsx"),
}

WIDTHS = {
    "shot_id": 12, "sequence_id": 12, "start_ts": 12, "end_ts": 12, "duration": 10,
    "priority": 12, "status": 14, "story_function": 28, "information_reveal": 28,
    "emotion": 16, "characters": 18, "scene": 18, "subject": 24, "action": 26,
    "composition": 22, "lighting": 22, "color_palette": 22, "reference_frames": 28,
    "asset_refs": 28, "consistency_anchor": 36, "image_prompt": 48, "video_prompt": 48,
    "negative_prompt": 40, "notes": 32, "frame_path": 32, "output_file": 32,
    "fix_strategy": 32, "final_note": 32, "description": 32, "prompt_anchor": 36,
}

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(color="FFFFFF", bold=True)
THIN = Side(style="thin", color="D9E2F3")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def load_schema(schema_name: str) -> Dict:
    with (SCHEMA_DIR / schema_name).open("r", encoding="utf-8") as f:
        return json.load(f)


def write_validation_rules(ws, sheet_def: Dict) -> None:
    ws.append(["field", "required", "allowed_values", "notes"])
    headers = sheet_def.get("headers", [])
    required = set(sheet_def.get("required", []))
    validations = sheet_def.get("validations", {})
    for field in headers:
        allowed = ";".join(validations.get(field, [])) if field in validations else ""
        ws.append([field, "yes" if field in required else "no", allowed, ""])


def style_sheet(ws) -> None:
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for cell in ws[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = BORDER
    for idx, cell in enumerate(ws[1], start=1):
        width = WIDTHS.get(str(cell.value), 18)
        ws.column_dimensions[cell.column_letter].width = width
    ws.row_dimensions[1].height = 28


def add_dropdowns(ws, headers: List[str], validations: Dict[str, List[str]], max_row: int = 500) -> None:
    header_to_col = {h: i + 1 for i, h in enumerate(headers)}
    for field, values in validations.items():
        if field not in header_to_col or not values:
            continue
        # Excel inline list has length limits. These lists are intentionally short.
        formula = '"' + ','.join(values) + '"'
        dv = DataValidation(type="list", formula1=formula, allow_blank=True)
        ws.add_data_validation(dv)
        col = header_to_col[field]
        col_letter = ws.cell(row=1, column=col).column_letter
        dv.add(f"{col_letter}2:{col_letter}{max_row}")


def create_workbook(schema: Dict, output_path: Path) -> None:
    wb = Workbook()
    default = wb.active
    wb.remove(default)

    for sheet_name, sheet_def in schema["sheets"].items():
        ws = wb.create_sheet(sheet_name)
        headers = sheet_def.get("headers", [])
        if sheet_name == "validation_rules" and not headers:
            headers = ["field", "required", "allowed_values", "notes"]
        ws.append(headers)
        if sheet_name == "validation_rules":
            # Use the first non-validation sheet as the source for validation rules.
            source = None
            for candidate, candidate_def in schema["sheets"].items():
                if candidate != "validation_rules":
                    source = candidate_def
                    break
            if source:
                ws.delete_rows(1)
                write_validation_rules(ws, source)
        add_dropdowns(ws, headers, sheet_def.get("validations", {}))
        style_sheet(ws)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output_path)


def create_all(project_dir: Path) -> List[Path]:
    outputs = []
    for schema_name, rel_dest in DESTINATIONS.items():
        schema = load_schema(schema_name)
        dest = project_dir / rel_dest
        create_workbook(schema, dest)
        outputs.append(dest)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Create xlsx templates for an AIGC video workflow project.")
    parser.add_argument("project_dir", help="Target project directory")
    args = parser.parse_args()
    project_dir = Path(args.project_dir).expanduser().resolve()
    outputs = create_all(project_dir)
    for path in outputs:
        print(path)


if __name__ == "__main__":
    main()
