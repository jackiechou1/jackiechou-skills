#!/usr/bin/env python3
"""Export a production-ready storyboard workbook from video-reference analysis.json.

The workbook is intended for remake planning and modification, not only reporting.
It contains a standard shot-script table, seconds scripts, prompt pack, assets,
and editable production-tracking columns.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

WORK_DIR_NAME = "_work"

try:
    from openpyxl import Workbook
    from openpyxl.comments import Comment
    from openpyxl.formatting.rule import FormulaRule
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.worksheet.datavalidation import DataValidation
    from openpyxl.utils import get_column_letter
except Exception as exc:  # pragma: no cover - shown at runtime if dependency is missing
    raise SystemExit("openpyxl is required to create storyboard-script.xlsx") from exc


# ---------- basic helpers ----------


def load_json(path: Path, default: Dict[str, Any] | None = None) -> Dict[str, Any]:
    if not path.exists():
        return default or {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def find_project_file(project: Path, *parts: str) -> Path:
    candidates = [project.joinpath(*parts)]
    if len(parts) == 1:
        candidates.append(project / "json" / parts[0])
    if parts:
        head, tail = parts[0], parts[1:]
        if head in {"01-analysis", "analysis"}:
            candidates.extend([
                project / "analysis" / Path(*tail),
                project / "analysis" / "csv" / Path(*tail),
            ])
        elif head in {"02-report", "report"}:
            candidates.extend([
                project / "report" / Path(*tail),
                project / "report" / "html" / Path(*tail),
                project / "report" / "md" / Path(*tail),
                project / "report" / "json" / Path(*tail),
            ])
    candidates.append(project / WORK_DIR_NAME / Path(*parts))
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def text(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return ", ".join(text(x) for x in value)
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def number(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def duration_display(value: Any) -> str:
    try:
        return f"{float(value):.2f}s"
    except Exception:
        return text(value)


def as_list(value: Any) -> List[Any]:
    return value if isinstance(value, list) else []


def safe_sheet_name(name: str) -> str:
    invalid = "[]:*?/\\"
    for ch in invalid:
        name = name.replace(ch, "-")
    return name[:31] or "Sheet"


# ---------- style helpers ----------


HEADER_FILL = "1F2937"
HEADER_FONT = "FFFFFF"
SUB_FILL = "E5E7EB"
LIGHT_FILL = "F8FAFC"
BLUE_FILL = "DBEAFE"
GREEN_FILL = "DCFCE7"
YELLOW_FILL = "FEF3C7"
RED_FILL = "FEE2E2"
PURPLE_FILL = "EDE9FE"
BORDER_COLOR = "D1D5DB"
MUTED_FONT = "6B7280"


thin = Side(style="thin", color=BORDER_COLOR)
medium = Side(style="medium", color="9CA3AF")


def style_title(cell, fill: str = HEADER_FILL) -> None:
    cell.fill = PatternFill("solid", fgColor=fill)
    cell.font = Font(color=HEADER_FONT, bold=True, size=14)
    cell.alignment = Alignment(horizontal="left", vertical="center")


def style_header(row_cells, fill: str = HEADER_FILL) -> None:
    for cell in row_cells:
        cell.fill = PatternFill("solid", fgColor=fill)
        cell.font = Font(color=HEADER_FONT, bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(top=thin, left=thin, right=thin, bottom=thin)


def style_body(ws, min_row: int, max_row: int, min_col: int, max_col: int) -> None:
    for row in ws.iter_rows(min_row=min_row, max_row=max_row, min_col=min_col, max_col=max_col):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = Border(top=thin, left=thin, right=thin, bottom=thin)


def set_widths(ws, widths: Dict[str, float]) -> None:
    for col, width in widths.items():
        ws.column_dimensions[col].width = width


def freeze_filter(ws, table_range: str) -> None:
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = table_range


def add_link(cell, target: str, display: str | None = None) -> None:
    if not target:
        return
    cell.value = display or target
    cell.hyperlink = target
    cell.style = "Hyperlink"


# ---------- data normalization ----------


def stage_for_time(stages: List[Dict[str, Any]], t: float) -> str:
    for stage in stages:
        start = number(stage.get("start"), -1.0)
        end = number(stage.get("end"), -1.0)
        if start <= t <= end:
            return text(stage.get("name"))
    return ""


def asset_lookup(assets: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    lookup: Dict[str, Dict[str, Any]] = {}
    for asset in assets:
        if not isinstance(asset, dict):
            continue
        aid = text(asset.get("id"))
        if aid:
            lookup[aid] = asset
            lookup[f"image {aid}"] = asset
            lookup[f"图片{aid}"] = asset
        sid = text(asset.get("shot_id"))
        if sid and sid not in lookup:
            lookup[f"shot {sid}"] = asset
    return lookup


def related_asset_path(shot: Dict[str, Any], lookup: Dict[str, Dict[str, Any]]) -> str:
    ref = text(shot.get("asset_ref"))
    if ref in lookup:
        return text(lookup[ref].get("path"))
    sid_key = f"shot {text(shot.get('id'))}"
    if sid_key in lookup:
        return text(lookup[sid_key].get("path"))
    return ""


def prompt_rows(data: Dict[str, Any]) -> List[List[Any]]:
    rows: List[List[Any]] = []
    style = data.get("style_layer") or {}
    if style.get("reusable_prompt_block"):
        rows.append(["style_prompt", "Reusable Style Prompt", text(style.get("reusable_prompt_block")), "global"])
    if data.get("full_submission_prompt"):
        rows.append(["full_submission", "Full Multi-image Submission Prompt", text(data.get("full_submission_prompt")), "global"])
    if data.get("compressed_6_frame_prompt"):
        rows.append(["compressed_frames", "Compressed Functional-frame Prompt", text(data.get("compressed_6_frame_prompt")), "global"])
    for pack in as_list(data.get("prompt_packs")):
        if isinstance(pack, dict):
            rows.append([text(pack.get("name") or pack.get("type") or "prompt_pack"), text(pack.get("title") or pack.get("name") or "Prompt Pack"), text(pack.get("prompt") or pack.get("content") or pack), text(pack.get("scope") or "custom")])
    for shot in as_list(data.get("shots")):
        if isinstance(shot, dict) and shot.get("single_shot_prompt"):
            rows.append([f"shot_{int(shot.get('id') or 0):03d}", text(shot.get("title")), text(shot.get("single_shot_prompt")), f"shot {shot.get('id')}"])
    return rows


def script_rows(data: Dict[str, Any]) -> List[List[Any]]:
    scripts = data.get("seconds_scripts") or {}
    rows: List[List[Any]] = []
    labels = {
        "complete_45_55": "Complete 45-55s",
        "complete_45_60": "Complete 45-60s",
        "compressed_24_30": "Compressed 24-30s",
    }
    for key, label in labels.items():
        for r in as_list(scripts.get(key)):
            if isinstance(r, dict):
                rows.append([label, text(r.get("time")), text(r.get("content")), text(r.get("shot_ids")), text(r.get("asset_refs")), text(r.get("notes"))])
    custom = scripts.get("custom_versions") or scripts.get("custom_variants") or []
    for version in as_list(custom):
        if not isinstance(version, dict):
            continue
        name = text(version.get("name") or "Custom Version")
        for r in as_list(version.get("rows")):
            if isinstance(r, dict):
                rows.append([name, text(r.get("time")), text(r.get("content")), text(r.get("shot_ids")), text(r.get("asset_refs")), text(r.get("notes"))])
    return rows


# ---------- sheet writers ----------


def write_overview(wb: Workbook, data: Dict[str, Any], seed: Dict[str, Any], output_paths: Dict[str, str]) -> None:
    ws = wb.active
    ws.title = "01_Overview"
    ws.sheet_view.showGridLines = False
    ws.merge_cells("A1:D1")
    ws["A1"] = "Video Reference Decomposition Package"
    style_title(ws["A1"])
    ws.row_dimensions[1].height = 26

    case = data.get("case") or {}
    profile = data.get("content_profile") or {}
    theme = data.get("report_theme") or {}
    strategy = data.get("production_strategy") or {}
    shots = as_list(data.get("shots"))

    rows = [
        ["Case title", text(case.get("title") or seed.get("title"))],
        ["Source platform", text(case.get("source_platform") or seed.get("source_platform"))],
        ["Original duration", duration_display(case.get("original_duration") or seed.get("duration"))],
        ["Effective shot count", case.get("effective_shot_count") or len(shots)],
        ["Content type", text(profile.get("content_type") or case.get("video_type"))],
        ["Story mode", text(profile.get("story_mode"))],
        ["Production goal", text(profile.get("production_goal"))],
        ["Target platform", text(profile.get("target_platform"))],
        ["Report theme", text(theme.get("name") if isinstance(theme, dict) else theme)],
        ["ASR / subtitle status", text(case.get("asr_status") or (seed.get("asr_status") or {}).get("message"))],
        ["One sentence", text(case.get("one_sentence"))],
        ["Core reusable value", text(case.get("core_reusable_value"))],
        ["Remake angle", text(strategy.get("remake_angle"))],
        ["Must preserve", text(strategy.get("must_preserve"))],
        ["Can compress", text(strategy.get("can_compress"))],
        ["Risks", text(strategy.get("risks"))],
    ]
    ws.append([])
    ws.append(["Field", "Value"])
    style_header(ws[3], HEADER_FILL)
    for r in rows:
        ws.append(r)

    out_start = ws.max_row + 2
    ws.cell(out_start, 1, "Output files")
    ws.cell(out_start, 1).font = Font(bold=True, size=13)
    ws.cell(out_start + 1, 1, "Asset")
    ws.cell(out_start + 1, 2, "Path")
    style_header(ws[out_start + 1], HEADER_FILL)
    row_i = out_start + 2
    for label, path in output_paths.items():
        ws.cell(row_i, 1, label)
        add_link(ws.cell(row_i, 2), path)
        row_i += 1

    set_widths(ws, {"A": 24, "B": 80, "C": 18, "D": 18})
    style_body(ws, 4, ws.max_row, 1, 2)
    ws.freeze_panes = "A4"


def write_storyboard(wb: Workbook, data: Dict[str, Any]) -> None:
    ws = wb.create_sheet("02_Storyboard")
    ws.sheet_view.showGridLines = False

    headers = [
        "Shot ID", "Stage", "Source Start (s)", "Source End (s)", "Source Duration (s)",
        "Remake Duration", "Priority", "Beat / Intent", "Shot Type", "Shot Size / Framing",
        "Camera Angle", "Camera Movement", "Lens / FOV", "Scene / Location", "Subject / Role / UI",
        "Blocking / Motion", "Visual Content", "Action / Emotion / Info Change", "Composition / Layering", "Lighting / Color",
        "Dialogue / Subtitle / VO", "Sound Design", "Transition / Bridge", "Function / Continuity",
        "Asset Ref", "Asset Path / Thumbnail", "Evidence", "Single-shot AI Video Prompt",
        "Negative Constraints", "Generation Notes", "Remake / Edit Notes", "Status", "Owner", "Reviewer Notes"
    ]
    ws.append(headers)
    style_header(ws[1], HEADER_FILL)
    ws.row_dimensions[1].height = 36

    stages = as_list(data.get("stages"))
    assets = as_list(data.get("assets"))
    lookup = asset_lookup([a for a in assets if isinstance(a, dict)])
    shots = [s for s in as_list(data.get("shots")) if isinstance(s, dict)]

    for shot in shots:
        sid = int(shot.get("id") or len(ws["A"]))
        start = number(shot.get("start"))
        end = number(shot.get("end"))
        visual = text(shot.get("visual"))
        # These optional fields let a refined analysis.json drive a more formal production table.
        row = [
            sid,
            text(shot.get("stage") or stage_for_time(stages, start)),
            start,
            end,
            None,
            text(shot.get("suggested_duration")),
            text(shot.get("priority")),
            text(shot.get("beat") or shot.get("intent") or ""),
            text(shot.get("shot_type") or shot.get("camera") or ""),
            text(shot.get("shot_size") or shot.get("framing") or ""),
            text(shot.get("camera_angle") or ""),
            text(shot.get("camera_movement") or ""),
            text(shot.get("lens") or shot.get("focal_length") or ""),
            text(shot.get("scene") or shot.get("location") or ""),
            text(shot.get("subject") or shot.get("role") or shot.get("ui_state") or ""),
            text(shot.get("blocking") or shot.get("subject_motion") or ""),
            visual,
            text(shot.get("action_emotion")),
            text(shot.get("composition") or shot.get("layering") or ""),
            text(shot.get("lighting") or shot.get("color") or ""),
            text(shot.get("subtitle")),
            text(shot.get("sound_design")),
            text(shot.get("transition")),
            text(shot.get("function_bridge")),
            text(shot.get("asset_ref")),
            related_asset_path(shot, lookup),
            text(shot.get("evidence")),
            text(shot.get("single_shot_prompt")),
            text(shot.get("negative_prompt")),
            text(shot.get("generation_notes")),
            text(shot.get("remake_notes") or shot.get("edit_notes") or ""),
            text(shot.get("status") or "To do"),
            text(shot.get("owner") or ""),
            text(shot.get("reviewer_notes") or ""),
        ]
        ws.append(row)
        r = ws.max_row
        ws.cell(r, 5).value = f"=D{r}-C{r}"
        ws.cell(r, 5).number_format = "0.00"
        ws.cell(r, 3).number_format = "0.00"
        ws.cell(r, 4).number_format = "0.00"
        if row[25]:
            add_link(ws.cell(r, 26), row[25])

    max_row = max(ws.max_row, 2)
    freeze_filter(ws, f"A1:{get_column_letter(len(headers))}{max_row}")
    style_body(ws, 2, max_row, 1, len(headers))

    widths = {
        "A": 9, "B": 18, "C": 13, "D": 13, "E": 15, "F": 15, "G": 14, "H": 20,
        "I": 16, "J": 18, "K": 16, "L": 18, "M": 16, "N": 20, "O": 20, "P": 22,
        "Q": 38, "R": 34, "S": 24, "T": 20, "U": 30, "V": 24, "W": 22, "X": 28,
        "Y": 14, "Z": 34, "AA": 28, "AB": 60, "AC": 28, "AD": 28, "AE": 28, "AF": 14, "AG": 16, "AH": 30,
    }
    set_widths(ws, widths)
    for i in range(2, max_row + 1):
        ws.row_dimensions[i].height = 108

    # dropdowns for production editing
    dv_priority = DataValidation(type="list", formula1='"must_keep,recommended,optional"', allow_blank=True)
    dv_status = DataValidation(type="list", formula1='"To do,In progress,Needs review,Approved,Retake,Done"', allow_blank=True)
    ws.add_data_validation(dv_priority)
    ws.add_data_validation(dv_status)
    dv_priority.add(f"G2:G{max_row}")
    dv_status.add(f"AF2:AF{max_row}")

    # highlight priority and status to make review easier
    ws.conditional_formatting.add(f"G2:G{max_row}", FormulaRule(formula=['G2="must_keep"'], fill=PatternFill("solid", fgColor=GREEN_FILL)))
    ws.conditional_formatting.add(f"G2:G{max_row}", FormulaRule(formula=['G2="optional"'], fill=PatternFill("solid", fgColor=YELLOW_FILL)))
    ws.conditional_formatting.add(f"AF2:AF{max_row}", FormulaRule(formula=['AF2="Retake"'], fill=PatternFill("solid", fgColor=RED_FILL)))
    ws.conditional_formatting.add(f"AF2:AF{max_row}", FormulaRule(formula=['AF2="Approved"'], fill=PatternFill("solid", fgColor=GREEN_FILL)))

    # Comments clarify how producers should edit the workbook.
    ws["AE1"].comment = Comment("Use this column for human remake decisions: shorten, merge, reshoot, change prompt, change subtitle, or remove.", "video-reference-decomposer")
    ws["AB1"].comment = Comment("Prompt should be grounded in the source frame and style; adjust for the target AI-video tool.", "video-reference-decomposer")


def write_scripts(wb: Workbook, data: Dict[str, Any]) -> None:
    ws = wb.create_sheet("03_Scripts")
    ws.sheet_view.showGridLines = False
    headers = ["Version", "Time", "Content", "Related Shots", "Asset Refs", "Notes"]
    ws.append(headers)
    style_header(ws[1], HEADER_FILL)
    rows = script_rows(data)
    for row in rows:
        ws.append(row)
    max_row = max(ws.max_row, 2)
    freeze_filter(ws, f"A1:F{max_row}")
    style_body(ws, 2, max_row, 1, 6)
    set_widths(ws, {"A": 22, "B": 16, "C": 72, "D": 18, "E": 22, "F": 36})
    for i in range(2, max_row + 1):
        ws.row_dimensions[i].height = 54


def write_prompts(wb: Workbook, data: Dict[str, Any]) -> None:
    ws = wb.create_sheet("04_Prompt_Pack")
    ws.sheet_view.showGridLines = False
    headers = ["Prompt ID", "Title", "Prompt Content", "Scope"]
    ws.append(headers)
    style_header(ws[1], HEADER_FILL)
    for row in prompt_rows(data):
        ws.append(row)
    max_row = max(ws.max_row, 2)
    freeze_filter(ws, f"A1:D{max_row}")
    style_body(ws, 2, max_row, 1, 4)
    set_widths(ws, {"A": 18, "B": 32, "C": 96, "D": 18})
    for i in range(2, max_row + 1):
        ws.row_dimensions[i].height = 90


def write_assets(wb: Workbook, data: Dict[str, Any]) -> None:
    ws = wb.create_sheet("05_Assets")
    ws.sheet_view.showGridLines = False
    headers = ["Asset ID", "Title", "Related Shot", "Role / Use", "Path", "Upload Order", "Notes"]
    ws.append(headers)
    style_header(ws[1], HEADER_FILL)
    for idx, asset in enumerate(as_list(data.get("assets")), 1):
        if not isinstance(asset, dict):
            continue
        ws.append([
            text(asset.get("id")), text(asset.get("title")), text(asset.get("shot_id")),
            text(asset.get("role")), text(asset.get("path")), idx, text(asset.get("notes")),
        ])
        if asset.get("path"):
            add_link(ws.cell(ws.max_row, 5), text(asset.get("path")))
    max_row = max(ws.max_row, 2)
    freeze_filter(ws, f"A1:G{max_row}")
    style_body(ws, 2, max_row, 1, 7)
    set_widths(ws, {"A": 12, "B": 28, "C": 14, "D": 44, "E": 72, "F": 14, "G": 36})
    for i in range(2, max_row + 1):
        ws.row_dimensions[i].height = 54


def write_checklist(wb: Workbook, data: Dict[str, Any]) -> None:
    ws = wb.create_sheet("06_Remake_Checklist")
    ws.sheet_view.showGridLines = False
    headers = ["Area", "Checklist Item", "Why it matters", "Status", "Owner", "Notes"]
    ws.append(headers)
    style_header(ws[1], HEADER_FILL)
    strategy = data.get("production_strategy") or {}
    rows: List[List[str]] = []
    for item in as_list(strategy.get("must_preserve")):
        rows.append(["Must preserve", text(item), "Core to the reference's production value", "To do", "", ""])
    for item in as_list(strategy.get("can_compress")):
        rows.append(["Can compress", text(item), "Potential place to shorten remake", "To do", "", ""])
    for item in as_list(strategy.get("risks")):
        rows.append(["Risk", text(item), "Watch during generation/editing", "To do", "", ""])
    if not rows:
        rows = [
            ["Structure", "Confirm final shot count and order", "Avoid mechanical over-splitting or missing key beats", "To do", "", ""],
            ["Style", "Preserve camera language and lighting", "Keeps remake close to reference", "To do", "", ""],
            ["Prompt", "Review all single-shot prompts", "Prevents model drift and inconsistent characters/UI", "To do", "", ""],
        ]
    for row in rows:
        ws.append(row)
    max_row = max(ws.max_row, 2)
    freeze_filter(ws, f"A1:F{max_row}")
    style_body(ws, 2, max_row, 1, 6)
    set_widths(ws, {"A": 20, "B": 48, "C": 48, "D": 16, "E": 16, "F": 40})
    for i in range(2, max_row + 1):
        ws.row_dimensions[i].height = 45
    dv_status = DataValidation(type="list", formula1='"To do,In progress,Needs review,Approved,Retake,Done"', allow_blank=True)
    ws.add_data_validation(dv_status)
    dv_status.add(f"D2:D{max_row}")


# ---------- public API ----------


def export_storyboard_xlsx(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out_file: Path, output_paths: Dict[str, str] | None = None) -> Dict[str, Any]:
    out_file.parent.mkdir(parents=True, exist_ok=True)
    output_paths = output_paths or {}
    wb = Workbook()
    wb.properties.title = text((data.get("case") or {}).get("title") or seed.get("title") or "Video Reference Case")
    wb.properties.subject = "Standard storyboard script for video remake and modification"
    wb.properties.creator = "video-reference-decomposer"

    write_overview(wb, data, seed, output_paths)
    write_storyboard(wb, data)
    write_scripts(wb, data)
    write_prompts(wb, data)
    write_assets(wb, data)
    write_checklist(wb, data)

    # Workbook-level finishing touches.
    for ws in wb.worksheets:
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.sheet_view.zoomScale = 90
    wb.save(out_file)
    return {"excel_storyboard": out_file.as_posix(), "sheets": [ws.title for ws in wb.worksheets]}


def main() -> int:
    ap = argparse.ArgumentParser(description="export standard storyboard Excel workbook")
    ap.add_argument("--project", required=True)
    ap.add_argument("--analysis-json", required=True)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    project = Path(args.project).expanduser().resolve()
    analysis_path = Path(args.analysis_json).expanduser().resolve()
    out = Path(args.out).expanduser().resolve() if args.out else project / "report" / "storyboard-script.xlsx"
    data = load_json(analysis_path)
    seed = load_json(find_project_file(project, "case_seed.json"), {})
    result = export_storyboard_xlsx(project, data, seed, out)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
