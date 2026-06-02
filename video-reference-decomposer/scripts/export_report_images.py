#!/usr/bin/env python3
"""Export dense summary PNG pages for a video-reference report."""
from __future__ import annotations

import argparse
import json
import math
import textwrap
from pathlib import Path
from typing import Any, Dict, Iterable, List, Tuple

from PIL import Image, ImageDraw, ImageFont, ImageOps


PAGE_W = 1600
PAGE_H = 900
BG = "#f8f3ea"
PANEL = "#fffdf8"
PANEL_ALT = "#fff8ee"
LINE = "#d7c2a6"
TEXT = "#2d2017"
MUTED = "#6f5d4f"
ACCENT = "#593621"
ACCENT_LIGHT = "#f1dfc4"
TAG_BG = "#fff2dd"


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
    candidates.append(project / "_work" / Path(*parts))
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def resolve_path(project: Path, maybe_path: Any) -> Path:
    p = Path(str(maybe_path or ""))
    if not str(p):
        return p
    if p.is_absolute():
        return p
    direct = project / p
    if direct.exists():
        return direct
    work = project / "_work" / p
    return work if work.exists() else direct


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf" if bold else "C:/Windows/Fonts/simsun.ttc",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        p = Path(path)
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


FONT_H1 = font(42, bold=True)
FONT_H2 = font(26, bold=True)
FONT_H3 = font(22, bold=True)
FONT_BODY = font(20)
FONT_SMALL = font(17)
FONT_TAG = font(18, bold=True)


def new_page() -> Tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (PAGE_W, PAGE_H), BG)
    draw = ImageDraw.Draw(img)
    return img, draw


def rounded_panel(draw: ImageDraw.ImageDraw, box: Tuple[int, int, int, int], fill: str = PANEL, outline: str = LINE, radius: int = 26) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=2)


def draw_header(draw: ImageDraw.ImageDraw, title: str, subtitle: str = "") -> int:
    x = 70
    y = 42
    draw.text((x, y), title, font=FONT_H1, fill=ACCENT)
    if subtitle:
        draw.text((x, y + 54), subtitle, font=FONT_BODY, fill=MUTED)
        return y + 92
    return y + 64


def wrap_lines(text: str, width: int, font_obj: ImageFont.ImageFont) -> List[str]:
    if not text:
        return []
    avg = max(12, int(width / max(1, getattr(font_obj, "size", 18) * 0.9)))
    lines: List[str] = []
    for raw in str(text).splitlines():
        raw = raw.strip()
        if not raw:
            lines.append("")
            continue
        lines.extend(textwrap.wrap(raw, width=avg, break_long_words=False, break_on_hyphens=False) or [""])
    return lines


def short_text(value: Any, limit: int) -> str:
    text = str(value or "").strip()
    if len(text) <= limit:
        return text
    return text[: max(0, limit - 1)].rstrip() + "…"


def draw_text_block(draw: ImageDraw.ImageDraw, text: str, box: Tuple[int, int, int, int], *, font_obj: ImageFont.ImageFont = FONT_BODY, fill: str = TEXT, line_gap: int = 10, max_lines: int | None = None) -> None:
    x0, y0, x1, y1 = box
    lines = wrap_lines(text, x1 - x0, font_obj)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        if lines:
            lines[-1] = lines[-1].rstrip(" .，,") + "…"
    y = y0
    step = font_obj.size + line_gap
    for line in lines:
        if y + step > y1:
            break
        draw.text((x0, y), line, font=font_obj, fill=fill)
        y += step


def draw_title_bar(draw: ImageDraw.ImageDraw, x: int, y: int, text: str) -> int:
    bbox = draw.textbbox((0, 0), text, font=FONT_H2)
    w = bbox[2] - bbox[0] + 36
    h = bbox[3] - bbox[1] + 24
    draw.rounded_rectangle((x, y, x + w, y + h), radius=18, fill=ACCENT)
    draw.text((x + 18, y + 10), text, font=FONT_H2, fill="#ffffff")
    return y + h


def draw_tags(draw: ImageDraw.ImageDraw, tags: Iterable[str], x: int, y: int, max_width: int) -> int:
    cx = x
    cy = y
    row_h = 0
    for tag in [str(t) for t in tags if str(t).strip()]:
        bbox = draw.textbbox((0, 0), tag, font=FONT_TAG)
        tw = bbox[2] - bbox[0] + 28
        th = bbox[3] - bbox[1] + 18
        if cx + tw > x + max_width:
            cx = x
            cy += row_h + 10
            row_h = 0
        draw.rounded_rectangle((cx, cy, cx + tw, cy + th), radius=th // 2, fill=TAG_BG, outline=LINE, width=1)
        draw.text((cx + 14, cy + 8), tag, font=FONT_TAG, fill=ACCENT)
        cx += tw + 10
        row_h = max(row_h, th)
    return cy + row_h


def paste_cover(img: Image.Image, src: Path, box: Tuple[int, int, int, int]) -> None:
    if not src or not src.exists():
        return
    try:
        shot = Image.open(src).convert("RGB")
    except Exception:
        return
    target_w = box[2] - box[0]
    target_h = box[3] - box[1]
    shot = ImageOps.fit(shot, (target_w, target_h), method=Image.Resampling.LANCZOS)
    img.paste(shot, box[:2])


def metric_line(case: Dict[str, Any], seed: Dict[str, Any]) -> str:
    duration = case.get("original_duration") or seed.get("duration") or ""
    shots = case.get("effective_shot_count") or len(case.get("shots") or [])
    asr = case.get("asr_status") or ((seed.get("asr_status") or {}).get("message")) or "unknown"
    return f"时长 {duration}s  |  有效分镜 {shots}  |  ASR {asr}"


def stage_rows(data: Dict[str, Any]) -> List[str]:
    rows = []
    for stage in data.get("stages") or []:
        rows.append(f"{stage.get('name','')}  {stage.get('start','')}-{stage.get('end','')}s\n{stage.get('events','')}\n{stage.get('function','')}")
    return rows


def outline_rows(data: Dict[str, Any]) -> List[str]:
    rows = []
    for item in data.get("structure_outline") or []:
        text = str(item or "").strip()
        if text:
            rows.append(f"• {text}")
    return rows


def normalize_plan(data: Dict[str, Any], key: str) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for item in data.get(key) or []:
        if not isinstance(item, dict):
            continue
        shot_ids = ",".join(str(x) for x in (item.get("shot_ids") or []) if str(x).strip())
        out.append({
            "asset_ref": str(item.get("asset_ref") or "").strip(),
            "label": str(item.get("label") or "").strip(),
            "time": str(item.get("time") or "").strip(),
            "shot_ids": shot_ids,
        })
    return out


def prompt_plan_rows(data: Dict[str, Any], key: str) -> List[str]:
    rows = []
    for item in normalize_plan(data, key):
        asset_ref = item.get("asset_ref") or "@image"
        label = item.get("label") or ""
        shot_ids = item.get("shot_ids") or ""
        time = item.get("time") or ""
        suffix = f"（原分镜{shot_ids} / {time}）" if shot_ids or time else ""
        rows.append(f"@{asset_ref} = {label}{suffix}")
    return rows


def compact_script_rows(rows: List[Dict[str, Any]]) -> str:
    parts = []
    for row in rows:
        parts.append(f"{row.get('time','')}: {row.get('content','')}")
    return "\n".join(parts)


def asset_entries(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    assets = []
    for asset in data.get("assets") or []:
        if isinstance(asset, dict):
            assets.append(asset)
    return assets[:12]


def export_overview(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out: Path) -> Path:
    img, draw = new_page()
    top = draw_header(draw, str((data.get("case") or {}).get("title") or "Video Reference Case"), metric_line(data.get("case") or {}, seed))
    rounded_panel(draw, (60, top, 770, 840))
    rounded_panel(draw, (800, top, 1540, 840))
    draw_title_bar(draw, 90, top + 28, "本次重拆判断")
    rebuild = data.get("rebuild_judgment") or {}
    draw_text_block(draw, str(rebuild.get("decision") or ""), (96, top + 120, 734, top + 320), font_obj=FONT_BODY)
    draw_text_block(draw, str(rebuild.get("old_problem") or ""), (96, top + 332, 734, top + 500), font_obj=FONT_SMALL, fill=MUTED)
    tags_y = draw_tags(draw, rebuild.get("tags") or ((data.get("content_profile") or {}).get("mood_keywords") or []), 96, top + 520, 620)
    draw_text_block(draw, "内容画像\n" + "\n".join(
        f"{k}: {', '.join(map(str, v)) if isinstance(v, list) else v}" for k, v in (data.get("content_profile") or {}).items()
    ), (96, tags_y + 28, 734, 820), font_obj=FONT_SMALL, line_gap=8)
    draw_title_bar(draw, 830, top + 28, "视觉证据总览")
    contact = resolve_path(project, seed.get("frame_contact_sheet") or seed.get("scene_contact_sheet"))
    paste_cover(img, contact, (830, top + 120, 1510, top + 620))
    draw_text_block(draw, str(contact), (836, top + 640, 1500, 690), font_obj=FONT_SMALL, fill=MUTED, max_lines=2)
    dense_text = ""
    for section in data.get("custom_sections") or []:
        if isinstance(section, dict) and str(section.get("title", "")).strip() in {"高密度摘要", "Dense summary"}:
            dense_text = str(section.get("body") or "")
            break
    draw_text_block(draw, dense_text, (836, top + 710, 1500, 820), font_obj=FONT_BODY)
    img.save(out)
    return out


def export_structure(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out: Path) -> Path:
    img, draw = new_page()
    top = draw_header(draw, "结构拆解", str((data.get("case") or {}).get("core_reusable_value") or ""))
    rounded_panel(draw, (60, top, 1540, 840))
    draw_title_bar(draw, 90, top + 26, "结构闭环")
    chain_bottom = draw_tags(draw, data.get("story_chain") or [], 96, top + 108, 1360)
    y = chain_bottom + 28
    for row in stage_rows(data):
        rounded_panel(draw, (96, y, 1504, y + 94), fill=PANEL_ALT, radius=18)
        draw_text_block(draw, row, (114, y + 12, 1480, y + 82), font_obj=FONT_SMALL, line_gap=3, max_lines=3)
        y += 104
        if y > 650:
            break
    shots = data.get("shots") or []
    digest = []
    for shot in shots[:6]:
        digest.append(f"{int(shot.get('id') or 0):02d}. {shot.get('title','')} | {shot.get('start','')}-{shot.get('end','')}s | {shot.get('priority','')}")
    rounded_panel(draw, (96, 708, 1504, 820), fill=PANEL_ALT, radius=18)
    draw_text_block(draw, "镜头摘要\n" + "\n".join(digest), (114, 724, 1480, 804), font_obj=FONT_SMALL, line_gap=4, max_lines=4)
    img.save(out)
    return out


def export_scripts(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out: Path) -> Path:
    img, draw = new_page()
    top = draw_header(draw, "分段秒脚本版")
    rounded_panel(draw, (60, top, 1540, 840))
    draw_title_bar(draw, 90, top + 26, "45-55 秒完整版")
    draw_text_block(draw, compact_script_rows((data.get("seconds_scripts") or {}).get("complete_45_55") or []), (100, top + 110, 1488, top + 400), font_obj=FONT_SMALL, line_gap=7)
    draw_title_bar(draw, 90, top + 430, "24-30 秒压缩主干版")
    draw_text_block(draw, compact_script_rows((data.get("seconds_scripts") or {}).get("compressed_24_30") or []), (100, top + 514, 1488, 812), font_obj=FONT_SMALL, line_gap=7)
    img.save(out)
    return out


def export_style_strategy(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out: Path) -> Path:
    img, draw = new_page()
    top = draw_header(draw, "风格层 + 生产策略")
    rounded_panel(draw, (60, top, 760, 840))
    rounded_panel(draw, (800, top, 1540, 840))
    draw_title_bar(draw, 90, top + 26, "风格层")
    style = data.get("style_layer") or {}
    style_text = "\n".join([
        f"画面风格：{style.get('visual_style','')}",
        f"色彩光线：{style.get('color_light','')}",
        f"镜头语言：{style.get('camera_language','')}",
        f"剪辑节奏：{style.get('editing_rhythm','')}",
        f"声音字幕：{style.get('sound_subtitle','')}",
    ])
    draw_text_block(draw, style_text, (96, top + 120, 724, 808), font_obj=FONT_SMALL, line_gap=8)
    draw_title_bar(draw, 830, top + 26, "生产复刻策略")
    strategy = data.get("production_strategy") or {}
    strategy_lines = [str(strategy.get("remake_angle") or "")]
    for label, key in [("必须保留", "must_preserve"), ("可以压缩", "can_compress"), ("主要风险", "risks")]:
        items = strategy.get(key) or []
        if items:
            strategy_lines.append(f"{label}：")
            strategy_lines.extend([f"- {item}" for item in items])
    draw_text_block(draw, "\n".join(strategy_lines), (836, top + 120, 1504, 620), font_obj=FONT_SMALL, line_gap=7)
    draw_title_bar(draw, 830, top + 648, "全片串联提示词")
    draw_text_block(draw, str(data.get("full_submission_prompt") or ""), (836, top + 720, 1504, 814), font_obj=FONT_SMALL, line_gap=5, max_lines=3)
    img.save(out)
    return out


def export_assets(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out: Path) -> Path:
    img, draw = new_page()
    top = draw_header(draw, "素材映射表")
    rounded_panel(draw, (60, top, 1540, 840))
    assets = asset_entries(data)[:8]
    cols = 4
    gap = 18
    card_w = 332
    card_h = 150
    start_x = 96
    start_y = top + 34
    for idx, asset in enumerate(assets):
        col = idx % cols
        row = idx // cols
        x = start_x + col * (card_w + gap)
        y = start_y + row * (card_h + gap)
        rounded_panel(draw, (x, y, x + card_w, y + card_h), fill=PANEL_ALT, radius=18)
        img_box = (x + 10, y + 10, x + 130, y + 130)
        paste_cover(img, resolve_path(project, asset.get("path")), img_box)
        draw_text_block(draw, f"@{asset.get('id','')} {short_text(asset.get('title',''), 14)}", (x + 144, y + 16, x + card_w - 14, y + 48), font_obj=FONT_SMALL, fill=ACCENT, max_lines=2, line_gap=3)
        role = str(asset.get("role") or "").replace("主证据来自", "").strip()
        draw_text_block(draw, short_text(role, 26), (x + 144, y + 54, x + card_w - 14, y + 102), font_obj=FONT_SMALL, line_gap=4, max_lines=2)
        draw_text_block(draw, short_text(Path(str(asset.get("path") or "")).name, 22), (x + 144, y + 108, x + card_w - 14, y + 136), font_obj=FONT_SMALL, fill=MUTED, max_lines=1)
    img.save(out)
    return out


def export_structure(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out: Path) -> Path:
    img, draw = new_page()
    top = draw_header(draw, "结构拆解", str(data.get("structure_title") or (data.get("case") or {}).get("core_reusable_value") or ""))
    rounded_panel(draw, (60, top, 1540, 840))
    draw_title_bar(draw, 90, top + 26, str(data.get("structure_title") or "结构闭环"))
    y = top + 108
    outline_text = "\n".join(outline_rows(data))
    if outline_text:
        rounded_panel(draw, (96, y, 1504, y + 168), fill=PANEL_ALT, radius=18)
        draw_text_block(draw, outline_text, (114, y + 14, 1480, y + 152), font_obj=FONT_SMALL, line_gap=4, max_lines=6)
        y += 186
    chain_bottom = draw_tags(draw, data.get("story_chain") or [], 96, y, 1360)
    y = chain_bottom + 24
    for row in stage_rows(data):
        rounded_panel(draw, (96, y, 1504, y + 78), fill=PANEL_ALT, radius=18)
        draw_text_block(draw, row, (114, y + 10, 1480, y + 68), font_obj=FONT_SMALL, line_gap=2, max_lines=3)
        y += 88
        if y > 790:
            break
    img.save(out)
    return out


def export_style_strategy(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out: Path) -> Path:
    img, draw = new_page()
    top = draw_header(draw, "风格层 + 生产策略")
    rounded_panel(draw, (60, top, 760, 840))
    rounded_panel(draw, (800, top, 1540, 840))
    draw_title_bar(draw, 90, top + 26, "风格层")
    style = data.get("style_layer") or {}
    style_text = "\n".join([
        f"整体气质：{style.get('overall_video_style','')}",
        f"画面风格：{style.get('visual_style','')}",
        f"色彩光线：{style.get('color_light','')}",
        f"镜头语言：{style.get('camera_language','')}",
        f"剪辑节奏：{style.get('editing_rhythm','')}",
        f"声音字幕：{style.get('sound_subtitle','')}",
    ])
    draw_text_block(draw, style_text, (96, top + 120, 724, 808), font_obj=FONT_SMALL, line_gap=8)
    draw_title_bar(draw, 830, top + 26, "生产复刻策略")
    strategy = data.get("production_strategy") or {}
    strategy_lines = [str(strategy.get("remake_angle") or "")]
    for label, key in [("必须保留", "must_preserve"), ("可以压缩", "can_compress"), ("主要风险", "risks")]:
        items = strategy.get(key) or []
        if items:
            strategy_lines.append(f"{label}:")
            strategy_lines.extend([f"- {item}" for item in items[:2]])
    draw_text_block(draw, "\n".join(strategy_lines), (836, top + 120, 1504, 380), font_obj=FONT_SMALL, line_gap=5, max_lines=10)
    draw_title_bar(draw, 830, top + 436, "全片串联提交版")
    full_plan_text = "\n".join(prompt_plan_rows(data, "full_frame_plan"))
    if full_plan_text:
        draw_text_block(draw, full_plan_text, (836, top + 506, 1504, 604), font_obj=FONT_SMALL, line_gap=4, max_lines=4)
    draw_text_block(draw, str(data.get("full_submission_prompt") or ""), (836, top + 610, 1504, 700), font_obj=FONT_SMALL, line_gap=4, max_lines=3)
    draw_title_bar(draw, 830, top + 748, "即梦实战压缩版（6张剧情功能帧）")
    compact_plan_text = "\n".join(prompt_plan_rows(data, "compressed_frame_plan"))
    if compact_plan_text:
        draw_text_block(draw, compact_plan_text, (836, top + 818, 1504, 878), font_obj=FONT_SMALL, line_gap=3, max_lines=4)
    img.save(out)
    return out


def export_report_images(project: Path, data: Dict[str, Any], seed: Dict[str, Any], out_dir: Path) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    pages = [
        ("01-overview-rebuild.png", export_overview),
        ("02-structure-map.png", export_structure),
        ("03-seconds-scripts.png", export_scripts),
        ("04-style-strategy.png", export_style_strategy),
        ("05-asset-grid.png", export_assets),
    ]
    paths: List[str] = []
    for filename, fn in pages:
        target = out_dir / filename
        fn(project, data, seed, target)
        paths.append(target.as_posix())
    return {"report_images_dir": out_dir.as_posix(), "report_images": paths}


def main() -> int:
    ap = argparse.ArgumentParser(description="export dense summary PNG pages for a video-reference report")
    ap.add_argument("--project", required=True)
    ap.add_argument("--analysis-json", required=True)
    ap.add_argument("--out-dir", default="")
    args = ap.parse_args()

    project = Path(args.project).expanduser().resolve()
    analysis_path = Path(args.analysis_json).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else project / "report" / "images"
    data = load_json(analysis_path, {})
    seed = load_json(find_project_file(project, "case_seed.json"), {})
    result = export_report_images(project, data, seed, out_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
