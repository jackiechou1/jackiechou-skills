#!/usr/bin/env python3
"""Render an adaptive video-reference case as HTML, Markdown, and prompt files."""
from __future__ import annotations

import argparse
import csv
import html
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

WORK_DIR_NAME = "_work"


# ---------- basic io ----------

def load_json(path: Path, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if not path.exists():
        return default or {}
    return json.loads(path.read_text(encoding="utf-8-sig"))


def read_csv(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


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


def esc(x: Any) -> str:
    return html.escape("" if x is None else str(x), quote=True)


def md_text(x: Any) -> str:
    return "" if x is None else str(x).replace("\n", "  \n")


def has_cjk(data: Dict[str, Any]) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", json.dumps(data, ensure_ascii=False)))


# ---------- labels and themes ----------

def labels(zh: bool) -> Dict[str, str]:
    if zh:
        return {
            "subtitle": "参考视频 → 可复用 AI 生产资产",
            "duration": "原片时长",
            "shots": "有效分镜",
            "asr": "字幕 / ASR",
            "outputs": "输出资产",
            "theme": "自适应主题",
            "original_video": "原视频放映室",
            "evidence": "视觉证据总览",
            "profile": "内容画像",
            "rebuild": "本次拆解判断",
            "structure": "结构拆解",
            "style": "风格层：画面 / 声音 / 节奏",
            "strategy": "生产复刻策略",
            "asr_summary": "ASR / 字幕轨摘要",
            "rolling": "分镜滚动剧场",
            "assets": "素材映射表",
            "seconds": "分段秒脚本版",
            "full_prompt": "全片串联提交版",
            "compressed_prompt": "压缩剧情功能帧",
            "paths": "本地资产路径说明",
            "visual": "画面内容",
            "action": "动作 / 情绪 / 信息变化",
            "function": "作用与承接",
            "prompt": "单镜头 AI 视频提示词",
            "shot_evidence": "单镜判断依据",
            "negative": "负向约束",
            "sound": "声音设计",
            "transition": "转场 / 衔接",
            "notes": "生成备注",
            "subtitle_line": "对应台词 / 字幕",
            "copy": "复制",
            "complete": "45-55 秒完整版",
            "compressed": "24-30 秒压缩版",
            "not_provided": "未提供",
            "draft_notice": "提示：如 analysis.json 来自自动初稿，请结合关键帧和字幕继续精修语义内容。",
        }
    return {
        "subtitle": "reference video → reusable ai production assets",
        "duration": "original duration",
        "shots": "effective shots",
        "asr": "subtitle / asr",
        "outputs": "outputs",
        "theme": "adaptive theme",
        "original_video": "original video theater",
        "evidence": "visual evidence overview",
        "profile": "content profile",
        "rebuild": "decomposition judgment",
        "structure": "story / workflow structure",
        "style": "style layer: visual / sound / rhythm",
        "strategy": "production remake strategy",
        "asr_summary": "asr / subtitle track synopsis",
        "rolling": "rolling shot theater",
        "assets": "asset mapping table",
        "seconds": "seconds-script versions",
        "full_prompt": "full multi-image submission prompt",
        "compressed_prompt": "compressed functional-frame prompt",
        "paths": "local asset path notes",
        "visual": "visual content",
        "action": "action / emotion / information change",
        "function": "function / bridge",
        "prompt": "single-shot ai-video prompt",
        "shot_evidence": "shot evidence",
        "negative": "negative constraints",
        "sound": "sound design",
        "transition": "transition / bridge",
        "notes": "generation notes",
        "subtitle_line": "subtitle / asr line",
        "copy": "copy",
        "complete": "45-55 second complete version",
        "compressed": "24-30 second compressed version",
        "not_provided": "not provided",
        "draft_notice": "Note: if analysis.json comes from the automatic draft, refine semantic details using keyframes and subtitles.",
    }


THEME_ALIASES = {
    "auto": "editorial",
    "default": "editorial",
    "clean": "minimal",
    "business": "minimal",
    "premium": "luxury",
    "cute-pet": "cute",
}

THEMES: Dict[str, Dict[str, str]] = {
    "editorial": {
        "bg": "#f7f4ef", "panel": "#fffdf8", "panel2": "#f1ece3", "text": "#1f1b17", "muted": "#6e6257",
        "accent": "#795548", "accent2": "#2f6f73", "line": "#d8c9b8", "chip": "#ffffff", "hero": "linear-gradient(135deg,#f6efe4,#e8f1f2)",
    },
    "warm": {
        "bg": "#fff4df", "panel": "#fffaf1", "panel2": "#f5e5cc", "text": "#221407", "muted": "#755b40",
        "accent": "#9a4b22", "accent2": "#2e6f43", "line": "#dfb98d", "chip": "#fff7e8", "hero": "linear-gradient(135deg,#ffe5b9,#d78943)",
    },
    "cool": {
        "bg": "#eef6f8", "panel": "#fbfeff", "panel2": "#e2eef2", "text": "#102027", "muted": "#52676f",
        "accent": "#1d6f8f", "accent2": "#3b7a57", "line": "#bed4dd", "chip": "#f7fcff", "hero": "linear-gradient(135deg,#dff4ff,#b8d8e6)",
    },
    "dark": {
        "bg": "#111217", "panel": "#1a1d25", "panel2": "#252936", "text": "#f2f4f8", "muted": "#aeb6c4",
        "accent": "#9b7cff", "accent2": "#53d6c6", "line": "#363b4d", "chip": "#222635", "hero": "linear-gradient(135deg,#191b24,#352a65)",
    },
    "tech": {
        "bg": "#edf4ff", "panel": "#fbfdff", "panel2": "#e4ecf8", "text": "#0b1623", "muted": "#526178",
        "accent": "#1967d2", "accent2": "#00a38c", "line": "#c1d2e8", "chip": "#f5f9ff", "hero": "linear-gradient(135deg,#dbeafe,#b7f7ee)",
    },
    "documentary": {
        "bg": "#efede8", "panel": "#fbfaf7", "panel2": "#e5e0d8", "text": "#1a1a18", "muted": "#62605b",
        "accent": "#3f3a34", "accent2": "#7d5f2f", "line": "#cfc7ba", "chip": "#f7f4ee", "hero": "linear-gradient(135deg,#f0ede4,#cac1b2)",
    },
    "nature": {
        "bg": "#eef6e9", "panel": "#fbfff8", "panel2": "#dfead8", "text": "#122016", "muted": "#526b53",
        "accent": "#2c6e3f", "accent2": "#6b8f23", "line": "#bcd5b6", "chip": "#f4fbef", "hero": "linear-gradient(135deg,#dff4c7,#9fc3a1)",
    },
    "luxury": {
        "bg": "#f5f0ea", "panel": "#fffdfb", "panel2": "#ebe2d8", "text": "#18120d", "muted": "#66584b",
        "accent": "#8a5a17", "accent2": "#2b2b2b", "line": "#d0b989", "chip": "#fffaf0", "hero": "linear-gradient(135deg,#fbf1d5,#c7a35a)",
    },
    "cute": {
        "bg": "#fff0f4", "panel": "#fffafd", "panel2": "#fde2ea", "text": "#251218", "muted": "#7d5662",
        "accent": "#d4517f", "accent2": "#4b8f77", "line": "#efb7c8", "chip": "#fff6fa", "hero": "linear-gradient(135deg,#ffe1ec,#ffd99f)",
    },
    "minimal": {
        "bg": "#f6f7f8", "panel": "#ffffff", "panel2": "#eef0f2", "text": "#151719", "muted": "#5f6670",
        "accent": "#111827", "accent2": "#2563eb", "line": "#d8dde3", "chip": "#f8fafc", "hero": "linear-gradient(135deg,#ffffff,#e5e7eb)",
    },
}


def text_blob(data: Dict[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False).lower()


def infer_theme(data: Dict[str, Any], seed: Dict[str, Any]) -> str:
    raw = data.get("report_theme")
    if isinstance(raw, dict):
        name = str(raw.get("name") or "auto").strip().lower()
    else:
        name = str(raw or "auto").strip().lower()
    name = THEME_ALIASES.get(name, name)
    if name in THEMES and name != "auto":
        return name
    blob = text_blob(data) + " " + text_blob(seed)
    if any(k in blob for k in ["game", "gaming", "cyber", "night", "concert", "dj", "suspense", "游戏", "夜", "演唱会"]):
        return "dark"
    if any(k in blob for k in ["screen", "software", "app", "saas", "interface", "cursor", "tech", "科技", "界面", "屏幕", "软件"]):
        return "tech"
    if any(k in blob for k in ["cat", "dog", "pet", "cute", "kitten", "puppy", "猫", "狗", "宠物", "可爱"]):
        return "cute"
    if any(k in blob for k in ["food", "cook", "home", "family", "vlog", "meal", "kitchen", "做饭", "家庭", "生活", "厨房"]):
        return "warm"
    if any(k in blob for k in ["travel", "outdoor", "nature", "mountain", "forest", "sea", "旅行", "户外", "自然", "山", "海"]):
        return "nature"
    if any(k in blob for k in ["luxury", "fashion", "beauty", "jewelry", "watch", "premium", "高端", "奢华", "美妆", "时尚"]):
        return "luxury"
    if any(k in blob for k in ["interview", "documentary", "news", "真实记录", "采访", "纪录"]):
        return "documentary"
    return "editorial"


# ---------- path helpers ----------

def resolve_path(project: Path, maybe_path: Any) -> Path:
    p = Path(str(maybe_path or ""))
    if not str(p):
        return p
    if p.is_absolute():
        return p
    return project / p


def html_path(project: Path, report_dir: Path, maybe_path: Any) -> str:
    if not maybe_path:
        return ""
    p = resolve_path(project, maybe_path)
    try:
        return os.path.relpath(p.resolve(), report_dir.resolve()).replace(os.sep, "/")
    except Exception:
        return str(maybe_path)


# ---------- derived assets ----------

def load_clip_map(project: Path) -> Dict[int, Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for clip_index in (
        project / "analysis" / "shots-frames" / "clip-index.csv",
        project / "01-analysis" / "shots-frames" / "clip-index.csv",
        project / "05-shot-clips" / "clip-index.csv",
    ):
        rows = read_csv(clip_index)
        if rows:
            break
    out: Dict[int, Dict[str, str]] = {}
    for r in rows:
        try:
            sid = int(r.get("id") or 0)
        except Exception:
            continue
        out[sid] = r
    return out


def load_frame_rows(project: Path, seed: Dict[str, Any]) -> List[Dict[str, str]]:
    frame_index = seed.get("frame_index")
    if frame_index:
        return read_csv(resolve_path(project, frame_index))
    return read_csv(find_project_file(project, "01-analysis", "frame-index.csv"))


def nearest_frame(frames: List[Dict[str, str]], t: float) -> Dict[str, str]:
    if not frames:
        return {}
    def distance(row: Dict[str, str]) -> float:
        try:
            return abs(float(row.get("timestamp") or 0) - t)
        except Exception:
            return 1e9
    return min(frames, key=distance)


def derive_assets(data: Dict[str, Any], project: Path, seed: Dict[str, Any]) -> List[Dict[str, Any]]:
    assets = data.get("assets")
    if isinstance(assets, list) and assets:
        return assets
    frames = load_frame_rows(project, seed)
    out: List[Dict[str, Any]] = []
    seen = set()
    for idx, shot in enumerate(data.get("shots") or [], 1):
        try:
            mid = (float(shot.get("start", 0)) + float(shot.get("end", 0))) / 2
        except Exception:
            mid = 0
        fr = nearest_frame(frames, mid)
        path = fr.get("relative_path") or fr.get("path") or ""
        if not path or path in seen:
            continue
        seen.add(path)
        out.append({
            "id": len(out) + 1,
            "title": shot.get("title") or f"image {idx}",
            "path": path,
            "shot_id": shot.get("id", idx),
            "role": shot.get("visual", ""),
        })
    return out


# ---------- html helpers ----------

def tags(items: Iterable[Any]) -> str:
    return "".join(f"<span class='tag'>{esc(x)}</span>" for x in items if str(x).strip())


def section(title: str, body: str, sid: str = "") -> str:
    if not body.strip():
        return ""
    attr = f" id='{esc(sid)}'" if sid else ""
    return f"<section class='section'{attr}><h2>{esc(title)}</h2>{body}</section>"


def field(title: str, body: Any) -> str:
    if body is None or not str(body).strip():
        return ""
    return f"<div class='field'><div class='field-title'>{esc(title)}</div><div>{esc(body)}</div></div>"


def prompt_box(text: Any, label: str) -> str:
    text = str(text or "").strip()
    if not text:
        return ""
    return f"<div class='prompt-wrap'><button class='copy-btn' data-copy>{esc(label)}</button><pre class='prompt'>{esc(text)}</pre></div>"


def simple_table(headers: List[str], rows: List[List[Any]]) -> str:
    if not rows:
        return ""
    th = "".join(f"<th>{esc(h)}</th>" for h in headers)
    trs = []
    for row in rows:
        trs.append("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>")
    return f"<div class='table-wrap'><table><thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>"


def script_list(rows: List[Dict[str, Any]], empty: str) -> str:
    if not rows:
        return f"<p class='muted'>{esc(empty)}</p>"
    items = []
    for r in rows:
        items.append(f"<li><b>{esc(r.get('time',''))}</b><span>{esc(r.get('content',''))}</span></li>")
    return "<ol class='script-list'>" + "".join(items) + "</ol>"


def path_note_rows(notes: List[Dict[str, Any]]) -> List[List[str]]:
    return [[str(n.get("label", "")), str(n.get("path", ""))] for n in notes if str(n.get("path", "")).strip()]


# ---------- build html ----------

def build_html(data: Dict[str, Any], seed: Dict[str, Any], project: Path, report_dir: Path) -> str:
    zh = has_cjk(data)
    L = labels(zh)
    theme_name = infer_theme(data, seed)
    theme = THEMES[theme_name]

    case = data.get("case") or {}
    profile = data.get("content_profile") or {}
    rebuild = data.get("rebuild_judgment") or {}
    style = data.get("style_layer") or {}
    strategy = data.get("production_strategy") or {}
    asr = data.get("asr_summary") or {}
    scripts = data.get("seconds_scripts") or {}
    shots = data.get("shots") or []
    assets = derive_assets(data, project, seed)
    clips = load_clip_map(project)

    video_src = html_path(project, report_dir, seed.get("source_video_project") or seed.get("source_video_original"))
    contact_src = html_path(project, report_dir, seed.get("frame_contact_sheet"))
    duration = case.get("original_duration") or seed.get("duration_display") or seed.get("duration") or ""
    if isinstance(duration, (int, float)):
        duration = f"{float(duration):.2f}s"
    shot_count = case.get("effective_shot_count") or len(shots)
    asr_status = case.get("asr_status") or (seed.get("asr_status") or {}).get("message", "") or L["not_provided"]
    outputs = case.get("outputs") or ["html", "markdown"]
    title = case.get("title") or seed.get("title") or "Video Reference Case"

    nav_items: List[Tuple[str, str]] = []
    def add_nav(sid: str, title_: str, condition: bool = True) -> None:
        if condition:
            nav_items.append((sid, title_))

    add_nav("video", L["original_video"], bool(video_src))
    add_nav("evidence", L["evidence"], bool(contact_src))
    add_nav("profile", L["profile"], bool(profile))
    add_nav("rebuild", L["rebuild"], bool(rebuild))
    add_nav("structure", L["structure"], bool(data.get("stages") or data.get("story_chain")))
    add_nav("style", L["style"], bool(style))
    add_nav("strategy", L["strategy"], bool(strategy))
    add_nav("asr", L["asr_summary"], bool(asr))
    add_nav("shots", L["rolling"], bool(shots))
    add_nav("assets", L["assets"], bool(assets))
    add_nav("seconds", L["seconds"], bool(scripts))
    add_nav("prompt", L["full_prompt"], bool(data.get("full_submission_prompt")))
    add_nav("paths", L["paths"], bool(data.get("path_notes")))

    nav_html = "".join(f"<a href='#{esc(sid)}'>{esc(name)}</a>" for sid, name in nav_items)

    hero = f"""
    <header class='hero'>
      <div class='pill'>{esc(L['subtitle'])}</div>
      <h1>{esc(title)}</h1>
      <p class='lede'>{esc(case.get('one_sentence') or '')}</p>
      <div class='core'>{esc(case.get('core_reusable_value') or '')}</div>
      <div class='metrics'>
        <div><b>{esc(duration)}</b><span>{esc(L['duration'])}</span></div>
        <div><b>{esc(shot_count)}</b><span>{esc(L['shots'])}</span></div>
        <div><b>{esc(asr_status)}</b><span>{esc(L['asr'])}</span></div>
        <div><b>{esc(theme_name)}</b><span>{esc(L['theme'])}</span></div>
      </div>
      <div class='tags'>{tags(outputs)}</div>
    </header>
    <nav class='nav'>{nav_html}</nav>
    """

    video_html = ""
    if video_src:
        video_html = section(L["original_video"], f"<div class='video-frame'><video controls preload='metadata' src='{esc(video_src)}'></video></div>", "video")

    evidence_html = ""
    if contact_src:
        evidence_html = section(L["evidence"], f"<div class='image-frame'><img src='{esc(contact_src)}' alt='contact sheet'></div>", "evidence")

    profile_rows = []
    for k, v in profile.items():
        if isinstance(v, list):
            v = ", ".join(map(str, v))
        profile_rows.append([k, v])
    profile_html = section(L["profile"], simple_table(["Field", "Value"], profile_rows), "profile") if profile_rows else ""

    rebuild_body = ""
    rebuild_body += field("Decision" if not zh else "判断", rebuild.get("decision"))
    rebuild_body += field("Problem / correction" if not zh else "问题 / 修正", rebuild.get("old_problem"))
    if rebuild.get("tags"):
        rebuild_body += f"<div class='tags block-tags'>{tags(rebuild.get('tags') or [])}</div>"
    rebuild_html = section(L["rebuild"], rebuild_body, "rebuild")

    chain = data.get("story_chain") or []
    stages = data.get("stages") or []
    structure_body = ""
    if chain:
        structure_body += "<div class='chain'>" + "".join(f"<div>{esc(x)}</div>" for x in chain) + "</div>"
    if stages:
        stage_rows = [[s.get("name", ""), f"{s.get('start','')}-{s.get('end','')}", s.get("events", ""), s.get("function", "")] for s in stages]
        structure_body += simple_table(["Stage" if not zh else "阶段", "Time" if not zh else "时间", "Events" if not zh else "事件", "Function" if not zh else "作用"], stage_rows)
    structure_html = section(L["structure"], structure_body, "structure")

    style_body = "".join([
        field("Visual style" if not zh else "画面风格", style.get("visual_style")),
        field("Color / light" if not zh else "色彩与光线", style.get("color_light")),
        field("Camera language" if not zh else "镜头语言", style.get("camera_language")),
        field("Editing rhythm" if not zh else "剪辑节奏", style.get("editing_rhythm")),
        field("Sound / subtitle" if not zh else "声音与字幕", style.get("sound_subtitle")),
        prompt_box(style.get("reusable_prompt_block"), L["copy"]),
    ])
    style_html = section(L["style"], style_body, "style")

    strategy_body = ""
    if strategy:
        strategy_body += field("Remake angle" if not zh else "复刻角度", strategy.get("remake_angle"))
        for key, title_ in [("must_preserve", "Must preserve" if not zh else "必须保留"), ("can_compress", "Can compress" if not zh else "可以压缩"), ("risks", "Risks" if not zh else "风险")]:
            val = strategy.get(key)
            if isinstance(val, list):
                strategy_body += f"<div class='field'><div class='field-title'>{esc(title_)}</div><div class='tags'>{tags(val)}</div></div>"
            else:
                strategy_body += field(title_, val)
    strategy_html = section(L["strategy"], strategy_body, "strategy")

    asr_rows = []
    for r in asr.get("rows") or []:
        asr_rows.append([r.get("id", ""), r.get("time", ""), r.get("text", ""), r.get("visual_cue", "")])
    asr_body = field("Note" if not zh else "说明", asr.get("note"))
    asr_body += simple_table(["#", "Time" if not zh else "时间", "Text" if not zh else "文本", "Visual cue" if not zh else "画面线索"], asr_rows)
    asr_html = section(L["asr_summary"], asr_body, "asr")

    shot_cards = []
    for i, s in enumerate(shots, 1):
        sid = int(s.get("id") or i)
        clip = clips.get(sid, {})
        clip_src = html_path(project, report_dir, clip.get("clip"))
        thumb_src = html_path(project, report_dir, clip.get("thumbnail"))
        media = ""
        if clip_src:
            media = f"<video controls preload='metadata' src='{esc(clip_src)}'></video>"
        elif thumb_src:
            media = f"<img src='{esc(thumb_src)}' alt='{esc(s.get('title',''))}'>"
        badges = tags([f"{s.get('start','')}-{s.get('end','')}s", s.get("suggested_duration", ""), s.get("priority", "")])
        card = f"""
        <article class='shot-card'>
          <div class='shot-head'><h3>{esc(str(sid).zfill(2))} {esc(s.get('title',''))}</h3><div>{badges}</div></div>
          <div class='shot-media'>{media}</div>
          {field(L['subtitle_line'], s.get('subtitle'))}
          {field(L['visual'], s.get('visual'))}
          {field(L['action'], s.get('action_emotion'))}
          {field(L['function'], s.get('function_bridge'))}
          {field(L['shot_evidence'], s.get('evidence'))}
          {field(L['sound'], s.get('sound_design'))}
          {field(L['transition'], s.get('transition'))}
          {field(L['negative'], s.get('negative_prompt'))}
          {field(L['notes'], s.get('generation_notes'))}
          {prompt_box(s.get('single_shot_prompt'), L['copy'])}
        </article>
        """
        shot_cards.append(card)
    shots_html = section(L["rolling"], "".join(shot_cards), "shots")

    asset_cards = []
    for a in assets:
        img = html_path(project, report_dir, a.get("path"))
        img_tag = f"<img src='{esc(img)}' alt='{esc(a.get('title',''))}'>" if img else ""
        asset_cards.append(f"""
        <div class='asset-card'>
          <div class='asset-img'>{img_tag}</div>
          <b>@{esc(a.get('id',''))} {esc(a.get('title',''))}</b>
          <p>{esc(a.get('role',''))}</p>
          <code>{esc(a.get('path',''))}</code>
        </div>
        """)
    assets_html = section(L["assets"], f"<div class='asset-grid'>{''.join(asset_cards)}</div>", "assets")

    seconds_body = ""
    complete_rows = scripts.get("complete_45_55") or scripts.get("complete_45_60") or []
    if complete_rows:
        seconds_body += f"<h3>{esc(L['complete'])}</h3>" + script_list(complete_rows, L["not_provided"])
    if scripts.get("compressed_24_30"):
        seconds_body += f"<h3>{esc(L['compressed'])}</h3>" + script_list(scripts.get("compressed_24_30") or [], L["not_provided"])
    for custom in (scripts.get("custom_versions") or scripts.get("custom_variants") or []):
        seconds_body += f"<h3>{esc(custom.get('name','Custom version'))}</h3>" + script_list(custom.get("rows") or [], L["not_provided"])
    seconds_html = section(L["seconds"], seconds_body, "seconds")

    prompt_body = prompt_box(data.get("full_submission_prompt"), L["copy"])
    prompt_body += f"<h3>{esc(L['compressed_prompt'])}</h3>" + prompt_box(data.get("compressed_6_frame_prompt"), L["copy"])
    prompt_html = section(L["full_prompt"], prompt_body, "prompt")

    custom_html = ""
    for idx, cs in enumerate(data.get("custom_sections") or [], 1):
        body = str(cs.get("body") or "")
        if body.strip():
            custom_html += section(cs.get("title") or f"Custom section {idx}", f"<p>{esc(body)}</p>", f"custom-{idx}")

    path_html = section(L["paths"], simple_table(["Label" if not zh else "标签", "Path" if not zh else "路径"], path_note_rows(data.get("path_notes") or [])), "paths")

    css_vars = "\n".join(f"--{k}:{v};" for k, v in theme.items())
    css = f"""
    <style>
    :root {{ {css_vars} }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',Arial,sans-serif; background: radial-gradient(circle at top left, color-mix(in srgb, var(--accent) 10%, transparent), transparent 30%), var(--bg); color:var(--text); line-height:1.65; }}
    .page {{ width:min(1080px, calc(100% - 32px)); margin:28px auto 56px; }}
    .hero {{ background:var(--hero); border:1px solid var(--line); border-radius:28px; padding:34px; box-shadow:0 18px 60px rgba(0,0,0,.10); position:relative; overflow:hidden; }}
    .hero:after {{ content:""; position:absolute; right:-80px; top:-80px; width:260px; height:260px; border-radius:50%; border:34px solid rgba(255,255,255,.28); pointer-events:none; }}
    .pill {{ display:inline-flex; padding:7px 14px; border-radius:999px; background:rgba(255,255,255,.65); color:var(--accent); font-weight:800; letter-spacing:.02em; }}
    h1 {{ font-size:clamp(34px, 6vw, 64px); line-height:1.05; margin:28px 0 14px; max-width:820px; }}
    .lede {{ font-size:18px; font-weight:700; max-width:850px; margin:0 0 16px; }}
    .core {{ background:rgba(255,255,255,.72); border-left:6px solid var(--accent2); border-radius:14px; padding:15px 18px; max-width:900px; margin:16px 0 22px; font-weight:650; }}
    .metrics {{ display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:14px; }}
    .metrics>div {{ background:rgba(255,255,255,.78); border:1px solid rgba(255,255,255,.6); border-radius:18px; padding:17px; }}
    .metrics b {{ display:block; font-size:22px; color:var(--accent); word-break:break-word; }}
    .metrics span {{ color:var(--muted); font-weight:650; }}
    .tags {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:16px; }}
    .tag {{ display:inline-flex; align-items:center; min-height:28px; padding:5px 10px; border-radius:999px; background:var(--chip); border:1px solid var(--line); color:var(--accent); font-weight:800; font-size:13px; }}
    .nav {{ display:flex; flex-wrap:wrap; gap:8px; position:sticky; top:0; z-index:10; margin:20px 0; padding:10px; background:color-mix(in srgb, var(--panel) 88%, transparent); border:1px solid var(--line); backdrop-filter: blur(12px); border-radius:18px; }}
    .nav a {{ text-decoration:none; color:var(--accent); background:var(--chip); border:1px solid var(--line); border-radius:999px; padding:7px 12px; font-weight:800; font-size:14px; }}
    .section {{ margin:22px 0; background:var(--panel); border:1px solid var(--line); border-radius:24px; padding:24px; box-shadow:0 14px 45px rgba(0,0,0,.055); }}
    .section h2 {{ margin:0 0 20px; display:inline-block; color:#fff; background:linear-gradient(135deg, var(--accent), color-mix(in srgb, var(--accent) 65%, #000)); border-radius:14px; padding:8px 16px; font-size:26px; }}
    .section h3 {{ margin:20px 0 12px; color:var(--accent); font-size:22px; }}
    .video-frame,.image-frame,.shot-media {{ border:1px solid var(--line); border-radius:18px; padding:12px; background:var(--panel2); overflow:hidden; }}
    video,img {{ max-width:100%; display:block; border-radius:12px; }}
    .video-frame video {{ width:100%; max-height:640px; background:#000; }}
    .image-frame img {{ width:100%; }}
    .field {{ background:color-mix(in srgb, var(--panel) 78%, var(--panel2)); border:1px solid var(--line); border-radius:16px; padding:14px 16px; margin:12px 0; }}
    .field-title {{ color:var(--accent2); font-weight:900; margin-bottom:5px; }}
    .table-wrap {{ overflow:auto; border:1px solid var(--line); border-radius:16px; }}
    table {{ width:100%; border-collapse:collapse; min-width:680px; background:var(--panel); }}
    th,td {{ border-bottom:1px solid var(--line); padding:12px 14px; vertical-align:top; text-align:left; }}
    th {{ background:var(--panel2); color:var(--accent); font-weight:900; }}
    .chain {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:10px; margin-bottom:16px; }}
    .chain div {{ padding:14px; border:1px solid var(--line); border-radius:16px; background:var(--panel2); font-weight:800; }}
    .prompt-wrap {{ position:relative; margin:12px 0; }}
    .copy-btn {{ position:absolute; right:10px; top:10px; border:1px solid var(--line); border-radius:999px; padding:6px 10px; background:var(--chip); color:var(--accent); font-weight:900; cursor:pointer; }}
    .prompt {{ white-space:pre-wrap; word-break:break-word; background:color-mix(in srgb, var(--panel2) 78%, #fff); border:1px solid var(--line); border-radius:16px; padding:44px 16px 16px; margin:0; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
    .shot-card {{ border:1px solid var(--line); border-radius:22px; padding:18px; margin:18px 0; background:linear-gradient(180deg, color-mix(in srgb, var(--panel) 94%, #fff), color-mix(in srgb, var(--panel2) 28%, var(--panel))); }}
    .shot-head {{ display:flex; justify-content:space-between; gap:14px; align-items:flex-start; flex-wrap:wrap; }}
    .shot-head h3 {{ margin:0 0 12px; }}
    .shot-media video,.shot-media img {{ width:100%; max-height:520px; object-fit:contain; background:#000; }}
    .asset-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; }}
    .asset-card {{ border:1px solid var(--line); border-radius:18px; padding:12px; background:var(--panel2); }}
    .asset-img {{ aspect-ratio:16/10; border-radius:13px; overflow:hidden; background:rgba(0,0,0,.08); margin-bottom:10px; display:grid; place-items:center; }}
    .asset-img img {{ width:100%; height:100%; object-fit:cover; }}
    .asset-card p {{ color:var(--muted); margin:8px 0; font-size:14px; }}
    code {{ display:block; color:var(--muted); font-size:12px; word-break:break-all; }}
    .script-list {{ padding-left:22px; }}
    .script-list li {{ margin:9px 0; }}
    .script-list b {{ color:var(--accent); margin-right:8px; }}
    .muted {{ color:var(--muted); }}
    .footer {{ color:var(--muted); text-align:center; margin:24px 0; }}
    @media (max-width: 760px) {{ .page {{ width:min(100% - 18px, 1080px); margin-top:10px; }} .hero,.section {{ padding:18px; border-radius:18px; }} .metrics {{ grid-template-columns:1fr 1fr; }} h1 {{ font-size:36px; }} table {{ min-width:560px; }} }}
    @media print {{ .nav,.copy-btn,video {{ display:none; }} body {{ background:white; }} .page {{ width:100%; }} .section,.hero {{ box-shadow:none; break-inside:avoid; }} }}
    </style>
    """

    js = """
    <script>
    document.querySelectorAll('[data-copy]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const text = btn.parentElement.querySelector('pre')?.innerText || '';
        try { await navigator.clipboard.writeText(text); btn.innerText = 'Copied'; setTimeout(()=>btn.innerText='Copy', 1200); }
        catch(e) { btn.innerText = 'Copy failed'; setTimeout(()=>btn.innerText='Copy', 1200); }
      });
    });
    </script>
    """

    body = "".join([
        hero,
        video_html,
        evidence_html,
        profile_html,
        rebuild_html,
        structure_html,
        style_html,
        strategy_html,
        asr_html,
        shots_html,
        assets_html,
        seconds_html,
        custom_html,
        prompt_html,
        path_html,
        f"<p class='footer'>{esc(L['draft_notice'])}</p>",
    ])

    return f"""<!doctype html>
<html lang='{'zh-CN' if zh else 'en'}'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>{esc(title)}</title>
{css}
</head>
<body><main class='page'>{body}</main>{js}</body>
</html>
"""


# ---------- html sequence override ----------
'''

def join_nonempty(values: Iterable[Any], sep: str = " / ") -> str:
    parts = [str(v).strip() for v in values if str(v or "").strip()]
    return sep.join(parts)


def theme_css(theme: Dict[str, str]) -> str:
    css_vars = "\n".join(f"--{k}:{v};" for k, v in theme.items())
    return f"""
    <style>
    :root {{ {css_vars} }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',Arial,sans-serif; background: radial-gradient(circle at top left, color-mix(in srgb, var(--accent) 10%, transparent), transparent 30%), var(--bg); color:var(--text); line-height:1.65; }}
    .page {{ width:min(1080px, calc(100% - 32px)); margin:28px auto 56px; }}
    .hero,.compact-hero {{ background:var(--hero); border:1px solid var(--line); border-radius:28px; padding:34px; box-shadow:0 18px 60px rgba(0,0,0,.10); position:relative; overflow:hidden; }}
    .hero:after,.compact-hero:after {{ content:""; position:absolute; right:-80px; top:-80px; width:260px; height:260px; border-radius:50%; border:34px solid rgba(255,255,255,.28); pointer-events:none; }}
    .compact-hero {{ margin-bottom:20px; }}
    .pill {{ display:inline-flex; padding:7px 14px; border-radius:999px; background:rgba(255,255,255,.65); color:var(--accent); font-weight:800; letter-spacing:.02em; }}
    h1 {{ font-size:clamp(34px, 6vw, 64px); line-height:1.05; margin:28px 0 14px; max-width:820px; }}
    .lede {{ font-size:18px; font-weight:700; max-width:850px; margin:0 0 16px; }}
    .core {{ background:rgba(255,255,255,.72); border-left:6px solid var(--accent2); border-radius:14px; padding:15px 18px; max-width:900px; margin:16px 0 22px; font-weight:650; }}
    .metrics {{ display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:14px; }}
    .metrics>div {{ background:rgba(255,255,255,.78); border:1px solid rgba(255,255,255,.6); border-radius:18px; padding:17px; }}
    .metrics b {{ display:block; font-size:22px; color:var(--accent); word-break:break-word; }}
    .metrics span {{ color:var(--muted); font-weight:650; }}
    .tags {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:16px; }}
    .tag {{ display:inline-flex; align-items:center; min-height:28px; padding:5px 10px; border-radius:999px; background:var(--chip); border:1px solid var(--line); color:var(--accent); font-weight:800; font-size:13px; }}
    .nav,.sequence-nav {{ display:flex; flex-wrap:wrap; gap:8px; position:sticky; top:0; z-index:10; margin:20px 0; padding:10px; background:color-mix(in srgb, var(--panel) 88%, transparent); border:1px solid var(--line); backdrop-filter: blur(12px); border-radius:18px; }}
    .nav a,.sequence-nav a {{ text-decoration:none; color:var(--accent); background:var(--chip); border:1px solid var(--line); border-radius:999px; padding:7px 12px; font-weight:800; font-size:14px; }}
    .sequence-nav a.current {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
    .section {{ margin:22px 0; background:var(--panel); border:1px solid var(--line); border-radius:24px; padding:24px; box-shadow:0 14px 45px rgba(0,0,0,.055); }}
    .section h2 {{ margin:0 0 20px; display:inline-block; color:#fff; background:linear-gradient(135deg, var(--accent), color-mix(in srgb, var(--accent) 65%, #000)); border-radius:14px; padding:8px 16px; font-size:26px; }}
    .section h3 {{ margin:20px 0 12px; color:var(--accent); font-size:22px; }}
    .video-frame,.image-frame,.shot-media {{ border:1px solid var(--line); border-radius:18px; padding:12px; background:var(--panel2); overflow:hidden; }}
    video,img {{ max-width:100%; display:block; border-radius:12px; }}
    .video-frame video {{ width:100%; max-height:640px; background:#000; }}
    .image-frame img {{ width:100%; }}
    .field {{ background:color-mix(in srgb, var(--panel) 78%, var(--panel2)); border:1px solid var(--line); border-radius:16px; padding:14px 16px; margin:12px 0; }}
    .field-title {{ color:var(--accent2); font-weight:900; margin-bottom:5px; }}
    .table-wrap {{ overflow:auto; border:1px solid var(--line); border-radius:16px; }}
    table {{ width:100%; border-collapse:collapse; min-width:680px; background:var(--panel); }}
    th,td {{ border-bottom:1px solid var(--line); padding:12px 14px; vertical-align:top; text-align:left; }}
    th {{ background:var(--panel2); color:var(--accent); font-weight:900; }}
    .dense-table table {{ min-width:1600px; font-size:13px; line-height:1.45; }}
    .dense-table th,.dense-table td {{ padding:10px 12px; }}
    .chain {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:10px; margin-bottom:16px; }}
    .chain div {{ padding:14px; border:1px solid var(--line); border-radius:16px; background:var(--panel2); font-weight:800; }}
    .prompt-wrap {{ position:relative; margin:12px 0; }}
    .copy-btn {{ position:absolute; right:10px; top:10px; border:1px solid var(--line); border-radius:999px; padding:6px 10px; background:var(--chip); color:var(--accent); font-weight:900; cursor:pointer; }}
    .prompt {{ white-space:pre-wrap; word-break:break-word; background:color-mix(in srgb, var(--panel2) 78%, #fff); border:1px solid var(--line); border-radius:16px; padding:44px 16px 16px; margin:0; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
    .shot-card {{ border:1px solid var(--line); border-radius:22px; padding:18px; margin:18px 0; background:linear-gradient(180deg, color-mix(in srgb, var(--panel) 94%, #fff), color-mix(in srgb, var(--panel2) 28%, var(--panel))); }}
    .shot-head {{ display:flex; justify-content:space-between; gap:14px; align-items:flex-start; flex-wrap:wrap; }}
    .shot-head h3 {{ margin:0 0 12px; }}
    .shot-media video,.shot-media img {{ width:100%; max-height:520px; object-fit:contain; background:#000; }}
    .asset-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; }}
    .asset-card {{ border:1px solid var(--line); border-radius:18px; padding:12px; background:var(--panel2); }}
    .asset-img {{ aspect-ratio:16/10; border-radius:13px; overflow:hidden; background:rgba(0,0,0,.08); margin-bottom:10px; display:grid; place-items:center; }}
    .asset-img img {{ width:100%; height:100%; object-fit:cover; }}
    .asset-card p {{ color:var(--muted); margin:8px 0; font-size:14px; }}
    code {{ display:block; color:var(--muted); font-size:12px; word-break:break-all; }}
    .script-list {{ padding-left:22px; }}
    .script-list li {{ margin:9px 0; }}
    .script-list b {{ color:var(--accent); margin-right:8px; }}
    .bullet-list {{ margin:8px 0 0; padding-left:20px; }}
    .bullet-list li {{ margin:8px 0; }}
    .pager {{ display:flex; justify-content:space-between; gap:14px; margin:24px 0 0; flex-wrap:wrap; }}
    .pager a {{ text-decoration:none; color:var(--accent); background:var(--chip); border:1px solid var(--line); border-radius:18px; padding:12px 16px; font-weight:800; }}
    .muted {{ color:var(--muted); }}
    .footer {{ color:var(--muted); text-align:center; margin:24px 0; }}
    @media (max-width: 760px) {{ .page {{ width:min(100% - 18px, 1080px); margin-top:10px; }} .hero,.compact-hero,.section {{ padding:18px; border-radius:18px; }} .metrics {{ grid-template-columns:1fr 1fr; }} h1 {{ font-size:36px; }} table {{ min-width:560px; }} .dense-table table {{ min-width:960px; }} }}
    @media print {{ .nav,.sequence-nav,.pager,.copy-btn,video {{ display:none; }} body {{ background:white; }} .page {{ width:100%; }} .section,.hero,.compact-hero {{ box-shadow:none; break-inside:avoid; }} }}
    </style>
    """


def behavior_js() -> str:
    return """
    <script>
    document.querySelectorAll('[data-copy]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const text = btn.parentElement.querySelector('pre')?.innerText || '';
        try { await navigator.clipboard.writeText(text); btn.innerText = 'Copied'; setTimeout(()=>btn.innerText='Copy', 1200); }
        catch(e) { btn.innerText = 'Copy failed'; setTimeout(()=>btn.innerText='Copy', 1200); }
      });
    });
    </script>
    """


def render_document(title: str, body: str, theme: Dict[str, str], zh: bool) -> str:
    return f"""<!doctype html>
<html lang='{'zh-CN' if zh else 'en'}'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>{esc(title)}</title>
{theme_css(theme)}
</head>
<body><main class='page'>{body}</main>{behavior_js()}</body>
</html>
BROKEN_BLOCK_END_MARKER


def director_storyboard_rows(data: Dict[str, Any]) -> List[List[Any]]:
    rows: List[List[Any]] = []
    shots = data.get("shots") or []
    for idx, shot in enumerate(shots, 1):
        sid = int(shot.get("id") or idx)
        start = shot.get("start", "")
        end = shot.get("end", "")
        try:
            source_time = f"{float(start):.2f}-{float(end):.2f}s"
        except Exception:
            source_time = f"{start}-{end}s"
        rows.append([
            sid,
            source_time,
            shot.get("suggested_duration", ""),
            shot.get("priority", ""),
            join_nonempty([shot.get("beat"), shot.get("intent"), shot.get("title")]),
            join_nonempty([shot.get("shot_type") or shot.get("camera"), shot.get("shot_size") or shot.get("framing"), shot.get("camera_angle"), shot.get("camera_movement"), shot.get("lens") or shot.get("focal_length")]),
            join_nonempty([shot.get("scene") or shot.get("location"), shot.get("subject") or shot.get("role") or shot.get("ui_state"), shot.get("blocking") or shot.get("subject_motion"), shot.get("composition") or shot.get("layering"), shot.get("lighting") or shot.get("color")]),
            shot.get("visual", ""),
            shot.get("action_emotion", ""),
            join_nonempty([shot.get("subtitle"), shot.get("sound_design"), shot.get("transition")]),
            shot.get("function_bridge", ""),
            shot.get("asset_ref", ""),
            shot.get("evidence", ""),
            shot.get("single_shot_prompt", ""),
            join_nonempty([shot.get("negative_prompt"), shot.get("generation_notes"), shot.get("remake_notes") or shot.get("edit_notes")]),
        ])
    return rows


def director_storyboard_section(data: Dict[str, Any], zh: bool) -> str:
    rows = director_storyboard_rows(data)
    if not rows:
        return ""
    headers = [
        "#" if not zh else "镜头",
        "Source" if not zh else "原片时段",
        "Remake" if not zh else "复刻时长",
        "Priority" if not zh else "优先级",
        "Beat / Intent" if not zh else "段落意图",
        "Camera" if not zh else "机位语法",
        "Staging" if not zh else "场面调度",
        "Visual" if not zh else "画面内容",
        "Action / Emotion" if not zh else "动作情绪",
        "Audio / Subtitle" if not zh else "声音字幕",
        "Function / Bridge" if not zh else "作用衔接",
        "Asset" if not zh else "素材索引",
        "Evidence" if not zh else "判断依据",
        "Single-shot Prompt" if not zh else "单镜头提示词",
        "Notes / Constraints" if not zh else "备注约束",
    ]
    return f"<div class='dense-table'>{simple_table(headers, rows)}</div>"


def build_case_render_payload(data: Dict[str, Any], seed: Dict[str, Any], project: Path, report_dir: Path) -> Dict[str, Any]:
    zh = has_cjk(data)
    L = labels(zh)
    theme_name = infer_theme(data, seed)
    theme = THEMES[theme_name]

    case = data.get("case") or {}
    profile = data.get("content_profile") or {}
    rebuild = data.get("rebuild_judgment") or {}
    style = data.get("style_layer") or {}
    strategy = data.get("production_strategy") or {}
    asr = data.get("asr_summary") or {}
    scripts = data.get("seconds_scripts") or {}
    shots = data.get("shots") or []
    assets = derive_assets(data, project, seed)
    clips = load_clip_map(project)

    video_src = html_path(project, report_dir, seed.get("source_video_project") or seed.get("source_video_original"))
    contact_src = html_path(project, report_dir, seed.get("frame_contact_sheet"))
    duration = case.get("original_duration") or seed.get("duration_display") or seed.get("duration") or ""
    if isinstance(duration, (int, float)):
        duration = f"{float(duration):.2f}s"
    shot_count = case.get("effective_shot_count") or len(shots)
    asr_status = case.get("asr_status") or (seed.get("asr_status") or {}).get("message", "") or L["not_provided"]
    outputs = case.get("outputs") or ["html", "markdown", "excel"]
    title = case.get("title") or seed.get("title") or "Video Reference Case"

    hero = f"""
    <header class='hero'>
      <div class='pill'>{esc(L['subtitle'])}</div>
      <h1>{esc(title)}</h1>
      <p class='lede'>{esc(case.get('one_sentence') or '')}</p>
      <div class='core'>{esc(case.get('core_reusable_value') or '')}</div>
      <div class='metrics'>
        <div><b>{esc(duration)}</b><span>{esc(L['duration'])}</span></div>
        <div><b>{esc(shot_count)}</b><span>{esc(L['shots'])}</span></div>
        <div><b>{esc(asr_status)}</b><span>{esc(L['asr'])}</span></div>
        <div><b>{esc(theme_name)}</b><span>{esc(L['theme'])}</span></div>
      </div>
      <div class='tags'>{tags(outputs)}</div>
    </header>
    """

    sections: List[Tuple[str, str, str]] = []

    def push_section(sid: str, section_title: str, body: str) -> None:
        html_block = section(section_title, body, sid)
        if html_block:
            sections.append((sid, section_title, html_block))

    if video_src:
        push_section("video", L["original_video"], f"<div class='video-frame'><video controls preload='metadata' src='{esc(video_src)}'></video></div>")
    if contact_src:
        push_section("evidence", L["evidence"], f"<div class='image-frame'><img src='{esc(contact_src)}' alt='contact sheet'></div>")

    profile_rows = []
    for key, value in profile.items():
        if isinstance(value, list):
            value = ", ".join(map(str, value))
        profile_rows.append([key, value])
    if profile_rows:
        push_section("profile", L["profile"], simple_table(["Field", "Value"], profile_rows))

    rebuild_body = ""
    rebuild_body += field("Decision" if not zh else "鍒ゆ柇", rebuild.get("decision"))
    rebuild_body += field("Problem / correction" if not zh else "闂 / 淇", rebuild.get("old_problem"))
    if rebuild.get("tags"):
        rebuild_body += f"<div class='tags block-tags'>{tags(rebuild.get('tags') or [])}</div>"
    push_section("rebuild", L["rebuild"], rebuild_body)

    chain = data.get("story_chain") or []
    stages = data.get("stages") or []
    structure_body = ""
    if chain:
        structure_body += "<div class='chain'>" + "".join(f"<div>{esc(item)}</div>" for item in chain) + "</div>"
    if stages:
        stage_rows = [[stage.get("name", ""), f"{stage.get('start','')}-{stage.get('end','')}", stage.get("events", ""), stage.get("function", "")] for stage in stages]
        structure_body += simple_table(["Stage" if not zh else "闃舵", "Time" if not zh else "鏃堕棿", "Events" if not zh else "浜嬩欢", "Function" if not zh else "浣滅敤"], stage_rows)
    push_section("structure", L["structure"], structure_body)

    style_body = "".join([
        field("Visual style" if not zh else "鐢婚潰椋庢牸", style.get("visual_style")),
        field("Color / light" if not zh else "鑹插僵涓庡厜绾?, style.get("color_light")),
        field("Camera language" if not zh else "闀滃ご璇█", style.get("camera_language")),
        field("Editing rhythm" if not zh else "鍓緫鑺傚", style.get("editing_rhythm")),
        field("Sound / subtitle" if not zh else "澹伴煶涓庡瓧骞?, style.get("sound_subtitle")),
        prompt_box(style.get("reusable_prompt_block"), L["copy"]),
    ])
    push_section("style", L["style"], style_body)

    strategy_body = ""
    if strategy:
        strategy_body += field("Remake angle" if not zh else "澶嶅埢瑙掑害", strategy.get("remake_angle"))
        for key, title_ in [("must_preserve", "Must preserve" if not zh else "蹇呴』淇濈暀"), ("can_compress", "Can compress" if not zh else "鍙互鍘嬬缉"), ("risks", "Risks" if not zh else "椋庨櫓")]:
            value = strategy.get(key)
            if isinstance(value, list):
                strategy_body += f"<div class='field'><div class='field-title'>{esc(title_)}</div><div class='tags'>{tags(value)}</div></div>"
            else:
                strategy_body += field(title_, value)
    push_section("strategy", L["strategy"], strategy_body)

    asr_rows = []
    for row in asr.get("rows") or []:
        asr_rows.append([row.get("id", ""), row.get("time", ""), row.get("text", ""), row.get("visual_cue", "")])
    asr_body = field("Note" if not zh else "璇存槑", asr.get("note"))
    asr_body += simple_table(["#", "Time" if not zh else "鏃堕棿", "Text" if not zh else "鏂囨湰", "Visual cue" if not zh else "鐢婚潰绾跨储"], asr_rows)
    push_section("asr", L["asr_summary"], asr_body)

    shot_cards = []
    for idx, shot in enumerate(shots, 1):
        sid = int(shot.get("id") or idx)
        clip = clips.get(sid, {})
        clip_src = html_path(project, report_dir, clip.get("clip"))
        thumb_src = html_path(project, report_dir, clip.get("thumbnail"))
        media = ""
        if clip_src:
            media = f"<video controls preload='metadata' src='{esc(clip_src)}'></video>"
        elif thumb_src:
            media = f"<img src='{esc(thumb_src)}' alt='{esc(shot.get('title',''))}'>"
        badges = tags([f"{shot.get('start','')}-{shot.get('end','')}s", shot.get("suggested_duration", ""), shot.get("priority", "")])
        shot_cards.append(f"""
        <article class='shot-card'>
          <div class='shot-head'><h3>{esc(str(sid).zfill(2))} {esc(shot.get('title',''))}</h3><div>{badges}</div></div>
          <div class='shot-media'>{media}</div>
          {field(L['subtitle_line'], shot.get('subtitle'))}
          {field(L['visual'], shot.get('visual'))}
          {field(L['action'], shot.get('action_emotion'))}
          {field(L['function'], shot.get('function_bridge'))}
          {field(L['shot_evidence'], shot.get('evidence'))}
          {field(L['sound'], shot.get('sound_design'))}
          {field(L['transition'], shot.get('transition'))}
          {field(L['negative'], shot.get('negative_prompt'))}
          {field(L['notes'], shot.get('generation_notes'))}
          {prompt_box(shot.get('single_shot_prompt'), L['copy'])}
        </article>
        """)
    push_section("shots", L["rolling"], "".join(shot_cards))

    push_section("storyboard-matrix", "Director storyboard matrix" if not zh else "导演级分镜矩阵", director_storyboard_section(data, zh))

    asset_cards = []
    for asset in assets:
        img = html_path(project, report_dir, asset.get("path"))
        img_tag = f"<img src='{esc(img)}' alt='{esc(asset.get('title',''))}'>" if img else ""
        asset_cards.append(f"""
        <div class='asset-card'>
          <div class='asset-img'>{img_tag}</div>
          <b>@{esc(asset.get('id',''))} {esc(asset.get('title',''))}</b>
          <p>{esc(asset.get('role',''))}</p>
          <code>{esc(asset.get('path',''))}</code>
        </div>
        """)
    push_section("assets", L["assets"], f"<div class='asset-grid'>{''.join(asset_cards)}</div>")

    seconds_body = ""
    complete_rows = scripts.get("complete_45_55") or scripts.get("complete_45_60") or []
    if complete_rows:
        seconds_body += f"<h3>{esc(L['complete'])}</h3>" + script_list(complete_rows, L["not_provided"])
    if scripts.get("compressed_24_30"):
        seconds_body += f"<h3>{esc(L['compressed'])}</h3>" + script_list(scripts.get("compressed_24_30") or [], L["not_provided"])
    for custom in (scripts.get("custom_versions") or scripts.get("custom_variants") or []):
        seconds_body += f"<h3>{esc(custom.get('name','Custom version'))}</h3>" + script_list(custom.get("rows") or [], L["not_provided"])
    push_section("seconds", L["seconds"], seconds_body)

    prompt_body = prompt_box(data.get("full_submission_prompt"), L["copy"])
    prompt_body += f"<h3>{esc(L['compressed_prompt'])}</h3>" + prompt_box(data.get("compressed_6_frame_prompt"), L["copy"])
    push_section("prompt", L["full_prompt"], prompt_body)

    custom_html = ""
    for idx, custom in enumerate(data.get("custom_sections") or [], 1):
        body = str(custom.get("body") or "")
        if body.strip():
            custom_html += section(custom.get("title") or f"Custom section {idx}", f"<p>{esc(body)}</p>", f"custom-{idx}")
    if custom_html:
        sections.append(("custom", "Custom", custom_html))

    push_section("paths", L["paths"], simple_table(["Label" if not zh else "鏍囩", "Path" if not zh else "璺緞"], path_note_rows(data.get("path_notes") or [])))

    nav_html = "".join(f"<a href='#{esc(sid)}'>{esc(section_title)}</a>" for sid, section_title, _ in sections)
    return {
        "zh": zh,
        "theme": theme,
        "title": title,
        "hero": hero + f"<nav class='nav'>{nav_html}</nav>",
        "one_sentence": case.get("one_sentence") or "",
        "draft_notice": L["draft_notice"],
        "sections": sections,
    }


def build_html(data: Dict[str, Any], seed: Dict[str, Any], project: Path, report_dir: Path) -> str:
    payload = build_case_render_payload(data, seed, project, report_dir)
    body = payload["hero"] + "".join(section_html for _, _, section_html in payload["sections"]) + f"<p class='footer'>{esc(payload['draft_notice'])}</p>"
    return render_document(payload["title"], body, payload["theme"], payload["zh"])


def build_html_sequence(data: Dict[str, Any], seed: Dict[str, Any], project: Path, report_dir: Path) -> Dict[str, str]:
    payload = build_case_render_payload(data, seed, project, report_dir)
    zh = payload["zh"]
    section_lookup = {sid: html for sid, _, html in payload["sections"]}
    page_defs = [
        ("00-overview.html", "Overview / Evidence" if not zh else "总览与证据", ["video", "evidence", "profile", "rebuild", "structure"]),
        ("01-style-strategy.html", "Style / Strategy / ASR" if not zh else "风格策略与字幕", ["style", "strategy", "asr", "custom"]),
        ("02-shot-breakdown.html", "Shot Breakdown" if not zh else "逐镜头拆解", ["shots"]),
        ("03-director-storyboard.html", "Director Storyboard" if not zh else "导演级分镜表", ["storyboard-matrix", "assets"]),
        ("04-prompts-and-paths.html", "Prompts / Paths" if not zh else "提示词与路径", ["seconds", "prompt", "paths"]),
    ]
    built: Dict[str, str] = {}
    total = len(page_defs)
    for idx, (filename, label, section_ids) in enumerate(page_defs):
        active_sections = [section_lookup[sid] for sid in section_ids if sid in section_lookup]
        if not active_sections and idx != 0:
            continue
        links = []
        for page_index, (page_filename, page_label, _) in enumerate(page_defs, 1):
            cls = "current" if page_filename == filename else ""
            links.append(f"<a class='{cls}' href='{esc(page_filename)}'>{esc(str(page_index).zfill(2))} {esc(page_label)}</a>")
        nav = f"<nav class='sequence-nav'>{''.join(links)}</nav>"
        if idx == 0:
            intro = payload["hero"]
        else:
            intro = f"""
            <header class='compact-hero'>
              <div class='pill'>{esc(str(idx + 1).zfill(2))} / {esc(str(total).zfill(2))}</div>
              <h1>{esc(payload['title'])}</h1>
              <p class='lede'>{esc(label)}</p>
              <div class='core'>{esc(payload['one_sentence'])}</div>
            </header>
            """
        prev_link = "<span></span>"
        next_link = f"<a href='case-report.html'>{esc('Full report' if not zh else '完整报告')}</a>"
        if idx > 0:
            prev_filename, prev_label, _ = page_defs[idx - 1]
            prev_link = f"<a href='{esc(prev_filename)}'>&larr; {esc(prev_label)}</a>"
        if idx + 1 < total:
            next_filename, next_label, _ = page_defs[idx + 1]
            next_link = f"<a href='{esc(next_filename)}'>{esc(next_label)} &rarr;</a>"
        body = nav + intro + "".join(active_sections) + f"<div class='pager'>{prev_link}{next_link}</div><p class='footer'>{esc(payload['draft_notice'])}</p>"
        built[(report_dir / filename).as_posix()] = render_document(f"{payload['title']} - {label}", body, payload["theme"], zh)
    return built


'''

def join_nonempty(values: Iterable[Any], sep: str = " / ") -> str:
    parts = [str(v).strip() for v in values if str(v or "").strip()]
    return sep.join(parts)


def theme_css(theme: Dict[str, str]) -> str:
    css_vars = "\n".join(f"--{k}:{v};" for k, v in theme.items())
    return f"""
    <style>
    :root {{ {css_vars} }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Hiragino Sans GB','Microsoft YaHei',Arial,sans-serif; background: radial-gradient(circle at top left, color-mix(in srgb, var(--accent) 10%, transparent), transparent 30%), var(--bg); color:var(--text); line-height:1.65; }}
    .page {{ width:min(1080px, calc(100% - 32px)); margin:28px auto 56px; }}
    .hero,.compact-hero {{ background:var(--hero); border:1px solid var(--line); border-radius:28px; padding:34px; box-shadow:0 18px 60px rgba(0,0,0,.10); position:relative; overflow:hidden; }}
    .hero:after,.compact-hero:after {{ content:""; position:absolute; right:-80px; top:-80px; width:260px; height:260px; border-radius:50%; border:34px solid rgba(255,255,255,.28); pointer-events:none; }}
    .compact-hero {{ margin-bottom:20px; }}
    .pill {{ display:inline-flex; padding:7px 14px; border-radius:999px; background:rgba(255,255,255,.65); color:var(--accent); font-weight:800; letter-spacing:.02em; }}
    h1 {{ font-size:clamp(34px, 6vw, 64px); line-height:1.05; margin:28px 0 14px; max-width:820px; }}
    .lede {{ font-size:18px; font-weight:700; max-width:850px; margin:0 0 16px; }}
    .core {{ background:rgba(255,255,255,.72); border-left:6px solid var(--accent2); border-radius:14px; padding:15px 18px; max-width:900px; margin:16px 0 22px; font-weight:650; }}
    .metrics {{ display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:14px; }}
    .metrics>div {{ background:rgba(255,255,255,.78); border:1px solid rgba(255,255,255,.6); border-radius:18px; padding:17px; }}
    .metrics b {{ display:block; font-size:22px; color:var(--accent); word-break:break-word; }}
    .metrics span {{ color:var(--muted); font-weight:650; }}
    .tags {{ display:flex; flex-wrap:wrap; gap:8px; margin-top:16px; }}
    .tag {{ display:inline-flex; align-items:center; min-height:28px; padding:5px 10px; border-radius:999px; background:var(--chip); border:1px solid var(--line); color:var(--accent); font-weight:800; font-size:13px; }}
    .nav,.sequence-nav {{ display:flex; flex-wrap:wrap; gap:8px; position:sticky; top:0; z-index:10; margin:20px 0; padding:10px; background:color-mix(in srgb, var(--panel) 88%, transparent); border:1px solid var(--line); backdrop-filter: blur(12px); border-radius:18px; }}
    .nav a,.sequence-nav a {{ text-decoration:none; color:var(--accent); background:var(--chip); border:1px solid var(--line); border-radius:999px; padding:7px 12px; font-weight:800; font-size:14px; }}
    .sequence-nav a.current {{ background:var(--accent); color:#fff; border-color:var(--accent); }}
    .section {{ margin:22px 0; background:var(--panel); border:1px solid var(--line); border-radius:24px; padding:24px; box-shadow:0 14px 45px rgba(0,0,0,.055); }}
    .section h2 {{ margin:0 0 20px; display:inline-block; color:#fff; background:linear-gradient(135deg, var(--accent), color-mix(in srgb, var(--accent) 65%, #000)); border-radius:14px; padding:8px 16px; font-size:26px; }}
    .section h3 {{ margin:20px 0 12px; color:var(--accent); font-size:22px; }}
    .video-frame,.image-frame,.shot-media {{ border:1px solid var(--line); border-radius:18px; padding:12px; background:var(--panel2); overflow:hidden; }}
    video,img {{ max-width:100%; display:block; border-radius:12px; }}
    .video-frame video {{ width:100%; max-height:640px; background:#000; }}
    .image-frame img {{ width:100%; }}
    .field {{ background:color-mix(in srgb, var(--panel) 78%, var(--panel2)); border:1px solid var(--line); border-radius:16px; padding:14px 16px; margin:12px 0; }}
    .field-title {{ color:var(--accent2); font-weight:900; margin-bottom:5px; }}
    .table-wrap {{ overflow:auto; border:1px solid var(--line); border-radius:16px; }}
    table {{ width:100%; border-collapse:collapse; min-width:680px; background:var(--panel); }}
    th,td {{ border-bottom:1px solid var(--line); padding:12px 14px; vertical-align:top; text-align:left; }}
    th {{ background:var(--panel2); color:var(--accent); font-weight:900; }}
    .dense-table table {{ min-width:1600px; font-size:13px; line-height:1.45; }}
    .dense-table th,.dense-table td {{ padding:10px 12px; }}
    .chain {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:10px; margin-bottom:16px; }}
    .chain div {{ padding:14px; border:1px solid var(--line); border-radius:16px; background:var(--panel2); font-weight:800; }}
    .prompt-wrap {{ position:relative; margin:12px 0; }}
    .copy-btn {{ position:absolute; right:10px; top:10px; border:1px solid var(--line); border-radius:999px; padding:6px 10px; background:var(--chip); color:var(--accent); font-weight:900; cursor:pointer; }}
    .prompt {{ white-space:pre-wrap; word-break:break-word; background:color-mix(in srgb, var(--panel2) 78%, #fff); border:1px solid var(--line); border-radius:16px; padding:44px 16px 16px; margin:0; font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
    .shot-card {{ border:1px solid var(--line); border-radius:22px; padding:18px; margin:18px 0; background:linear-gradient(180deg, color-mix(in srgb, var(--panel) 94%, #fff), color-mix(in srgb, var(--panel2) 28%, var(--panel))); }}
    .shot-head {{ display:flex; justify-content:space-between; gap:14px; align-items:flex-start; flex-wrap:wrap; }}
    .shot-head h3 {{ margin:0 0 12px; }}
    .shot-media video,.shot-media img {{ width:100%; max-height:520px; object-fit:contain; background:#000; }}
    .asset-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:16px; }}
    .asset-card {{ border:1px solid var(--line); border-radius:18px; padding:12px; background:var(--panel2); }}
    .asset-img {{ aspect-ratio:16/10; border-radius:13px; overflow:hidden; background:rgba(0,0,0,.08); margin-bottom:10px; display:grid; place-items:center; }}
    .asset-img img {{ width:100%; height:100%; object-fit:cover; }}
    .asset-card p {{ color:var(--muted); margin:8px 0; font-size:14px; }}
    code {{ display:block; color:var(--muted); font-size:12px; word-break:break-all; }}
    .script-list {{ padding-left:22px; }}
    .script-list li {{ margin:9px 0; }}
    .script-list b {{ color:var(--accent); margin-right:8px; }}
    .pager {{ display:flex; justify-content:space-between; gap:14px; margin:24px 0 0; flex-wrap:wrap; }}
    .pager a {{ text-decoration:none; color:var(--accent); background:var(--chip); border:1px solid var(--line); border-radius:18px; padding:12px 16px; font-weight:800; }}
    .muted {{ color:var(--muted); }}
    .footer {{ color:var(--muted); text-align:center; margin:24px 0; }}
    @media (max-width: 760px) {{ .page {{ width:min(100% - 18px, 1080px); margin-top:10px; }} .hero,.compact-hero,.section {{ padding:18px; border-radius:18px; }} .metrics {{ grid-template-columns:1fr 1fr; }} h1 {{ font-size:36px; }} table {{ min-width:560px; }} .dense-table table {{ min-width:960px; }} }}
    @media print {{ .nav,.sequence-nav,.pager,.copy-btn,video {{ display:none; }} body {{ background:white; }} .page {{ width:100%; }} .section,.hero,.compact-hero {{ box-shadow:none; break-inside:avoid; }} }}
    </style>
    """


def behavior_js() -> str:
    return """
    <script>
    document.querySelectorAll('[data-copy]').forEach(btn => {
      btn.addEventListener('click', async () => {
        const text = btn.parentElement.querySelector('pre')?.innerText || '';
        try { await navigator.clipboard.writeText(text); btn.innerText = 'Copied'; setTimeout(()=>btn.innerText='Copy', 1200); }
        catch(e) { btn.innerText = 'Copy failed'; setTimeout(()=>btn.innerText='Copy', 1200); }
      });
    });
    </script>
    """


def render_document(title: str, body: str, theme: Dict[str, str], zh: bool) -> str:
    return f"""<!doctype html>
<html lang='{'zh-CN' if zh else 'en'}'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>{esc(title)}</title>
{theme_css(theme)}
</head>
<body><main class='page'>{body}</main>{behavior_js()}</body>
</html>
"""


def director_storyboard_rows(data: Dict[str, Any]) -> List[List[Any]]:
    rows: List[List[Any]] = []
    shots = data.get("shots") or []
    for idx, shot in enumerate(shots, 1):
        sid = int(shot.get("id") or idx)
        start = shot.get("start", "")
        end = shot.get("end", "")
        try:
            source_time = f"{float(start):.2f}-{float(end):.2f}s"
        except Exception:
            source_time = f"{start}-{end}s"
        rows.append([
            sid,
            source_time,
            shot.get("suggested_duration", ""),
            shot.get("priority", ""),
            join_nonempty([shot.get("beat"), shot.get("intent"), shot.get("title")]),
            join_nonempty([shot.get("shot_type") or shot.get("camera"), shot.get("shot_size") or shot.get("framing"), shot.get("camera_angle"), shot.get("camera_movement"), shot.get("lens") or shot.get("focal_length")]),
            join_nonempty([shot.get("scene") or shot.get("location"), shot.get("subject") or shot.get("role") or shot.get("ui_state"), shot.get("blocking") or shot.get("subject_motion"), shot.get("composition") or shot.get("layering"), shot.get("lighting") or shot.get("color")]),
            shot.get("visual", ""),
            shot.get("action_emotion", ""),
            join_nonempty([shot.get("subtitle"), shot.get("sound_design"), shot.get("transition")]),
            shot.get("function_bridge", ""),
            shot.get("asset_ref", ""),
            shot.get("evidence", ""),
            shot.get("single_shot_prompt", ""),
            join_nonempty([shot.get("negative_prompt"), shot.get("generation_notes"), shot.get("remake_notes") or shot.get("edit_notes")]),
        ])
    return rows


def bullet_list(items: List[Any]) -> str:
    rows = [f"<li>{esc(item)}</li>" for item in items if str(item or "").strip()]
    if not rows:
        return ""
    return "<ul class='bullet-list'>" + "".join(rows) + "</ul>"


def normalize_plan_entries(data: Dict[str, Any], key: str) -> List[Dict[str, Any]]:
    raw = data.get(key) or []
    out: List[Dict[str, Any]] = []
    for item in raw:
        if not isinstance(item, dict):
            continue
        shot_ids = item.get("shot_ids") or []
        shot_text = ",".join(str(x) for x in shot_ids if str(x).strip())
        out.append({
            "asset_ref": str(item.get("asset_ref") or "").strip(),
            "label": str(item.get("label") or "").strip(),
            "time": str(item.get("time") or "").strip(),
            "shot_ids": shot_text,
        })
    return out


def fallback_plan_from_ids(data: Dict[str, Any], ids: List[int]) -> List[Dict[str, Any]]:
    shots = data.get("shots") or []
    out: List[Dict[str, Any]] = []
    for idx in ids:
        if idx < 1 or idx > len(shots):
            continue
        shot = shots[idx - 1]
        out.append({
            "asset_ref": str(shot.get("asset_ref") or f"image {idx}"),
            "label": str(shot.get("title") or f"shot {idx}"),
            "time": f"{shot.get('start', '')}-{shot.get('end', '')}s",
            "shot_ids": str(idx),
        })
    return out


def compressed_plan_entries(data: Dict[str, Any]) -> List[Dict[str, Any]]:
    plan = normalize_plan_entries(data, "compressed_frame_plan")
    if plan:
        return plan
    ids = []
    for item in data.get("compressed_frame_ids") or []:
        try:
            ids.append(int(item))
        except Exception:
            continue
    return fallback_plan_from_ids(data, ids)


def prompt_plan_table(plan: List[Dict[str, Any]], zh: bool) -> str:
    if not plan:
        return ""
    headers = ["Image", "Role", "Shot"] if not zh else ["图片", "承担内容", "原分镜"]
    rows = [[item.get("asset_ref", ""), item.get("label", ""), item.get("shot_ids", "")] for item in plan]
    return simple_table(headers, rows)


def build_structure_body(data: Dict[str, Any], zh: bool) -> str:
    chain = data.get("story_chain") or []
    stages = data.get("stages") or []
    outline = data.get("structure_outline") or []
    body = ""
    if outline:
        title = "Structure reasoning" if not zh else "结构拆解要点"
        body += f"<div class='field'><div class='field-title'>{esc(title)}</div>{bullet_list(outline)}</div>"
    if chain:
        body += "<div class='chain'>" + "".join(f"<div>{esc(item)}</div>" for item in chain) + "</div>"
    if stages:
        rows = [[stage.get("name", ""), f"{stage.get('start', '')}-{stage.get('end', '')}", stage.get("events", ""), stage.get("function", "")] for stage in stages]
        body += simple_table(["Stage" if not zh else "阶段", "Time" if not zh else "时间", "Events" if not zh else "事件", "Function" if not zh else "作用"], rows)
    return body


def build_prompt_body(data: Dict[str, Any], zh: bool) -> str:
    full_plan = normalize_plan_entries(data, "full_frame_plan")
    compact_plan = compressed_plan_entries(data)
    body = ""
    if full_plan:
        body += f"<h3>{esc('Keyframe function order' if not zh else '上传关键帧功能顺序')}</h3>"
        body += prompt_plan_table(full_plan, zh)
    body += prompt_box(data.get("full_submission_prompt"), "Copy" if not zh else "复制")
    compact_title = "Compressed functional version" if not zh else "即梦实战压缩版（6张剧情功能帧）"
    body += f"<h3>{esc(compact_title)}</h3>"
    if compact_plan:
        body += prompt_plan_table(compact_plan, zh)
    body += prompt_box(data.get("compressed_6_frame_prompt"), "Copy" if not zh else "复制")
    return body


def build_case_render_payload(data: Dict[str, Any], seed: Dict[str, Any], project: Path, report_dir: Path) -> Dict[str, Any]:
    zh = has_cjk(data)
    L = labels(zh)
    theme_name = infer_theme(data, seed)
    theme = THEMES[theme_name]

    case = data.get("case") or {}
    profile = data.get("content_profile") or {}
    rebuild = data.get("rebuild_judgment") or {}
    style = data.get("style_layer") or {}
    strategy = data.get("production_strategy") or {}
    asr = data.get("asr_summary") or {}
    scripts = data.get("seconds_scripts") or {}
    shots = data.get("shots") or []
    assets = derive_assets(data, project, seed)
    clips = load_clip_map(project)

    video_src = html_path(project, report_dir, seed.get("source_video_project") or seed.get("source_video_original"))
    contact_src = html_path(project, report_dir, seed.get("frame_contact_sheet"))
    duration = case.get("original_duration") or seed.get("duration_display") or seed.get("duration") or ""
    if isinstance(duration, (int, float)):
        duration = f"{float(duration):.2f}s"
    shot_count = case.get("effective_shot_count") or len(shots)
    asr_status = case.get("asr_status") or (seed.get("asr_status") or {}).get("message", "") or L["not_provided"]
    outputs = case.get("outputs") or ["linked html pages", "markdown", "excel"]
    title = case.get("title") or seed.get("title") or "Video Reference Case"

    hero = f"""
    <header class='hero'>
      <div class='pill'>{esc(L['subtitle'])}</div>
      <h1>{esc(title)}</h1>
      <p class='lede'>{esc(case.get('one_sentence') or '')}</p>
      <div class='core'>{esc(case.get('core_reusable_value') or '')}</div>
      <div class='metrics'>
        <div><b>{esc(duration)}</b><span>{esc(L['duration'])}</span></div>
        <div><b>{esc(shot_count)}</b><span>{esc(L['shots'])}</span></div>
        <div><b>{esc(asr_status)}</b><span>{esc(L['asr'])}</span></div>
        <div><b>{esc(theme_name)}</b><span>{esc(L['theme'])}</span></div>
      </div>
      <div class='tags'>{tags(outputs)}</div>
    </header>
    """

    sections: List[Tuple[str, str, str]] = []

    def push_section(sid: str, section_title: str, body: str) -> None:
        html_block = section(section_title, body, sid)
        if html_block:
            sections.append((sid, section_title, html_block))

    if video_src:
        push_section("video", L["original_video"], f"<div class='video-frame'><video controls preload='metadata' src='{esc(video_src)}'></video></div>")
    if contact_src:
        push_section("evidence", L["evidence"], f"<div class='image-frame'><img src='{esc(contact_src)}' alt='contact sheet'></div>")

    profile_rows = []
    for key, value in profile.items():
        if isinstance(value, list):
            value = ", ".join(map(str, value))
        profile_rows.append([key, value])
    if profile_rows:
        push_section("profile", L["profile"], simple_table(["Field", "Value"], profile_rows))

    rebuild_body = ""
    rebuild_body += field("Decision", rebuild.get("decision"))
    rebuild_body += field("Problem / correction", rebuild.get("old_problem"))
    if rebuild.get("tags"):
        rebuild_body += f"<div class='tags block-tags'>{tags(rebuild.get('tags') or [])}</div>"
    push_section("rebuild", L["rebuild"], rebuild_body)

    push_section("structure", L["structure"], build_structure_body(data, zh))

    style_body = "".join([
        field("Overall video style", style.get("overall_video_style")),
        field("Visual style", style.get("visual_style")),
        field("Color / light", style.get("color_light")),
        field("Camera language", style.get("camera_language")),
        field("Editing rhythm", style.get("editing_rhythm")),
        field("Sound / subtitle", style.get("sound_subtitle")),
        prompt_box(style.get("reusable_prompt_block"), L["copy"]),
    ])
    push_section("style", L["style"], style_body)

    strategy_body = ""
    if strategy:
        strategy_body += field("Remake angle", strategy.get("remake_angle"))
        for key, title_ in [("must_preserve", "Must preserve"), ("can_compress", "Can compress"), ("risks", "Risks")]:
            value = strategy.get(key)
            if isinstance(value, list):
                strategy_body += f"<div class='field'><div class='field-title'>{esc(title_)}</div><div class='tags'>{tags(value)}</div></div>"
            else:
                strategy_body += field(title_, value)
    push_section("strategy", L["strategy"], strategy_body)

    asr_rows = []
    for row in asr.get("rows") or []:
        asr_rows.append([row.get("id", ""), row.get("time", ""), row.get("text", ""), row.get("visual_cue", "")])
    asr_body = field("Note", asr.get("note"))
    asr_body += simple_table(["#", "Time", "Text", "Visual cue"], asr_rows)
    push_section("asr", L["asr_summary"], asr_body)

    shot_cards = []
    for idx, shot in enumerate(shots, 1):
        sid = int(shot.get("id") or idx)
        clip = clips.get(sid, {})
        clip_src = html_path(project, report_dir, clip.get("clip"))
        thumb_src = html_path(project, report_dir, clip.get("thumbnail"))
        media = ""
        if clip_src:
            media = f"<video controls preload='metadata' src='{esc(clip_src)}'></video>"
        elif thumb_src:
            media = f"<img src='{esc(thumb_src)}' alt='{esc(shot.get('title',''))}'>"
        badges = tags([f"{shot.get('start','')}-{shot.get('end','')}s", shot.get("suggested_duration", ""), shot.get("priority", "")])
        shot_cards.append(f"""
        <article class='shot-card'>
          <div class='shot-head'><h3>{esc(str(sid).zfill(2))} {esc(shot.get('title',''))}</h3><div>{badges}</div></div>
          <div class='shot-media'>{media}</div>
          {field(L['subtitle_line'], shot.get('subtitle'))}
          {field(L['visual'], shot.get('visual'))}
          {field(L['action'], shot.get('action_emotion'))}
          {field(L['function'], shot.get('function_bridge'))}
          {field(L['shot_evidence'], shot.get('evidence'))}
          {field(L['sound'], shot.get('sound_design'))}
          {field(L['transition'], shot.get('transition'))}
          {field(L['negative'], shot.get('negative_prompt'))}
          {field(L['notes'], shot.get('generation_notes'))}
          {prompt_box(shot.get('single_shot_prompt'), L['copy'])}
        </article>
        """)
    push_section("shots", L["rolling"], "".join(shot_cards))

    storyboard_rows = director_storyboard_rows(data)
    if storyboard_rows:
        headers = [
            "#", "Source", "Remake", "Priority", "Beat / Intent", "Camera", "Staging",
            "Visual", "Action / Emotion", "Audio / Subtitle", "Function / Bridge",
            "Asset", "Evidence", "Single-shot Prompt", "Notes / Constraints",
        ]
        push_section("storyboard-matrix", "Director storyboard matrix", f"<div class='dense-table'>{simple_table(headers, storyboard_rows)}</div>")

    asset_cards = []
    for asset in assets:
        img = html_path(project, report_dir, asset.get("path"))
        img_tag = f"<img src='{esc(img)}' alt='{esc(asset.get('title',''))}'>" if img else ""
        asset_cards.append(f"""
        <div class='asset-card'>
          <div class='asset-img'>{img_tag}</div>
          <b>@{esc(asset.get('id',''))} {esc(asset.get('title',''))}</b>
          <p>{esc(asset.get('role',''))}</p>
          <code>{esc(asset.get('path',''))}</code>
        </div>
        """)
    push_section("assets", L["assets"], f"<div class='asset-grid'>{''.join(asset_cards)}</div>")

    seconds_body = ""
    complete_rows = scripts.get("complete_45_55") or scripts.get("complete_45_60") or []
    if complete_rows:
        seconds_body += f"<h3>{esc(L['complete'])}</h3>" + script_list(complete_rows, L["not_provided"])
    if scripts.get("compressed_24_30"):
        seconds_body += f"<h3>{esc(L['compressed'])}</h3>" + script_list(scripts.get("compressed_24_30") or [], L["not_provided"])
    for custom in (scripts.get("custom_versions") or scripts.get("custom_variants") or []):
        seconds_body += f"<h3>{esc(custom.get('name','Custom version'))}</h3>" + script_list(custom.get("rows") or [], L["not_provided"])
    push_section("seconds", L["seconds"], seconds_body)

    push_section("prompt", L["full_prompt"], build_prompt_body(data, zh))

    custom_html = ""
    for idx, custom in enumerate(data.get("custom_sections") or [], 1):
        body = str(custom.get("body") or "")
        if body.strip():
            custom_html += section(custom.get("title") or f"Custom section {idx}", f"<p>{esc(body)}</p>", f"custom-{idx}")
    if custom_html:
        sections.append(("custom", "Custom", custom_html))

    push_section("paths", L["paths"], simple_table(["Label", "Path"], path_note_rows(data.get("path_notes") or [])))

    nav_html = "".join(f"<a href='#{esc(sid)}'>{esc(section_title)}</a>" for sid, section_title, _ in sections)
    return {
        "zh": zh,
        "theme": theme,
        "title": title,
        "hero": hero + f"<nav class='nav'>{nav_html}</nav>",
        "one_sentence": case.get("one_sentence") or "",
        "draft_notice": L["draft_notice"],
        "sections": sections,
    }


def build_html(data: Dict[str, Any], seed: Dict[str, Any], project: Path, report_dir: Path) -> str:
    payload = build_case_render_payload(data, seed, project, report_dir)
    body = payload["hero"] + "".join(section_html for _, _, section_html in payload["sections"]) + f"<p class='footer'>{esc(payload['draft_notice'])}</p>"
    return render_document(payload["title"], body, THEMES[infer_theme(data, seed)], payload["zh"])


def build_html_sequence(data: Dict[str, Any], seed: Dict[str, Any], project: Path, report_dir: Path) -> Dict[str, str]:
    payload = build_case_render_payload(data, seed, project, report_dir)
    zh = payload["zh"]
    theme = THEMES[infer_theme(data, seed)]
    section_lookup = {sid: html for sid, _, html in payload["sections"]}
    page_defs = [
        ("00-overview.html", "Overview / Evidence", ["video", "evidence", "profile", "rebuild", "structure"]),
        ("01-style-strategy.html", "Style / Strategy / ASR", ["style", "strategy", "asr", "custom"]),
        ("02-shot-breakdown.html", "Shot Breakdown", ["shots"]),
        ("03-director-storyboard.html", "Director Storyboard", ["storyboard-matrix", "assets"]),
        ("04-prompts-and-paths.html", "Prompts / Paths", ["seconds", "prompt", "paths"]),
    ]
    built: Dict[str, str] = {}
    total = len(page_defs)
    for idx, (filename, label, section_ids) in enumerate(page_defs):
        active_sections = [section_lookup[sid] for sid in section_ids if sid in section_lookup]
        if not active_sections and idx != 0:
            continue
        links = []
        for page_index, (page_filename, page_label, _) in enumerate(page_defs, 1):
            cls = "current" if page_filename == filename else ""
            links.append(f"<a class='{cls}' href='{esc(page_filename)}'>{esc(str(page_index).zfill(2))} {esc(page_label)}</a>")
        nav = f"<nav class='sequence-nav'>{''.join(links)}</nav>"
        if idx == 0:
            intro = payload["hero"]
        else:
            intro = f"""
            <header class='compact-hero'>
              <div class='pill'>{esc(str(idx + 1).zfill(2))} / {esc(str(total).zfill(2))}</div>
              <h1>{esc(payload['title'])}</h1>
              <p class='lede'>{esc(label)}</p>
              <div class='core'>{esc(payload['one_sentence'])}</div>
            </header>
            """
        prev_link = "<span></span>"
        next_link = "<a href='case-report.html'>Full report</a>"
        if idx > 0:
            prev_filename, prev_label, _ = page_defs[idx - 1]
            prev_link = f"<a href='{esc(prev_filename)}'>&larr; {esc(prev_label)}</a>"
        if idx + 1 < total:
            next_filename, next_label, _ = page_defs[idx + 1]
            next_link = f"<a href='{esc(next_filename)}'>{esc(next_label)} &rarr;</a>"
        body = nav + intro + "".join(active_sections) + f"<div class='pager'>{prev_link}{next_link}</div><p class='footer'>{esc(payload['draft_notice'])}</p>"
        built[(report_dir / filename).as_posix()] = render_document(f"{payload['title']} - {label}", body, theme, zh)
    return built


# ---------- markdown ----------

def md_table(headers: List[str], rows: List[List[Any]]) -> str:
    if not rows:
        return ""
    head = "| " + " | ".join(headers) + " |"
    sep = "| " + " | ".join(["---"] * len(headers)) + " |"
    body = []
    for row in rows:
        body.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in row) + " |")
    return "\n".join([head, sep] + body) + "\n"


def md_plan_table(plan: List[Dict[str, Any]], zh: bool) -> str:
    if not plan:
        return ""
    headers = ["Image", "Role", "Shot"] if not zh else ["图片", "承担内容", "原分镜"]
    rows = [[item.get("asset_ref", ""), item.get("label", ""), item.get("shot_ids", "")] for item in plan]
    return md_table(headers, rows)


def build_markdown(data: Dict[str, Any], seed: Dict[str, Any], project: Path) -> str:
    zh = has_cjk(data)
    L = labels(zh)
    case = data.get("case") or {}
    shots = data.get("shots") or []
    title = case.get("title") or seed.get("title") or "Video Reference Case"
    lines: List[str] = [f"# {md_text(title)}", ""]
    if case.get("one_sentence"):
        lines += [md_text(case.get("one_sentence")), ""]
    lines += [f"- {L['duration']}: {case.get('original_duration') or seed.get('duration_display') or ''}"]
    lines += [f"- {L['shots']}: {case.get('effective_shot_count') or len(shots)}"]
    lines += [f"- {L['theme']}: {infer_theme(data, seed)}", ""]

    if data.get("content_profile"):
        lines += [f"## {L['profile']}", ""]
        for k, v in (data.get("content_profile") or {}).items():
            if isinstance(v, list):
                v = ", ".join(map(str, v))
            lines.append(f"- **{k}**: {md_text(v)}")
        lines.append("")

    if data.get("rebuild_judgment"):
        r = data.get("rebuild_judgment") or {}
        lines += [f"## {L['rebuild']}", "", md_text(r.get("decision", "")), "", md_text(r.get("old_problem", "")), ""]

    if data.get("stages"):
        rows = [[s.get("name", ""), f"{s.get('start','')}-{s.get('end','')}", s.get("events", ""), s.get("function", "")] for s in data.get("stages") or []]
        lines += [f"## {L['structure']}", "", md_table(["Stage", "Time", "Events", "Function"], rows), ""]

    if data.get("style_layer"):
        st = data.get("style_layer") or {}
        lines += [f"## {L['style']}", ""]
        for k in ["visual_style", "color_light", "camera_language", "editing_rhythm", "sound_subtitle", "reusable_prompt_block"]:
            if st.get(k):
                lines += [f"### {k}", md_text(st.get(k)), ""]

    if shots:
        lines += [f"## {L['rolling']}", ""]
        for s in shots:
            lines += [f"### {str(s.get('id','')).zfill(2)} {md_text(s.get('title',''))}", ""]
            lines += [f"- Time: {s.get('start','')}-{s.get('end','')}s"]
            lines += [f"- Suggested duration: {md_text(s.get('suggested_duration',''))}"]
            lines += [f"- Priority: {md_text(s.get('priority',''))}"]
            if s.get("subtitle"):
                lines += [f"- {L['subtitle_line']}: {md_text(s.get('subtitle'))}"]
            lines += [f"- {L['visual']}: {md_text(s.get('visual',''))}"]
            lines += [f"- {L['action']}: {md_text(s.get('action_emotion',''))}"]
            lines += [f"- {L['function']}: {md_text(s.get('function_bridge',''))}"]
            for label_key, json_key in [(L['shot_evidence'], 'evidence'), (L['sound'], 'sound_design'), (L['transition'], 'transition'), (L['negative'], 'negative_prompt'), (L['notes'], 'generation_notes')]:
                if s.get(json_key):
                    lines += [f"- {label_key}: {md_text(s.get(json_key))}"]
            if s.get("single_shot_prompt"):
                lines += ["", "```", md_text(s.get("single_shot_prompt")), "```", ""]

    scripts = data.get("seconds_scripts") or {}
    if scripts:
        lines += [f"## {L['seconds']}", ""]
        for key, title in [("complete_45_55", L["complete"]), ("complete_45_60", L["complete"]), ("compressed_24_30", L["compressed"] )]:
            if scripts.get(key):
                lines += [f"### {title}", ""]
                for r in scripts.get(key) or []:
                    lines.append(f"- **{r.get('time','')}**: {md_text(r.get('content',''))}")
                lines.append("")
                if key == "complete_45_55" and scripts.get("complete_45_60"):
                    break

    full_plan = normalize_plan_entries(data, "full_frame_plan")
    if data.get("full_submission_prompt"):
        lines += [f"## {L['full_prompt']}", ""]
        if full_plan:
            lines += ["### Keyframe function order" if not zh else "### 上传关键帧功能顺序", "", md_plan_table(full_plan, zh), ""]
        lines += ["```", md_text(data.get("full_submission_prompt")), "```", ""]
    compact_plan = compressed_plan_entries(data)
    if data.get("compressed_6_frame_prompt"):
        lines += [f"## {'Compressed functional version' if not zh else '即梦实战压缩版（6张剧情功能帧）'}", ""]
        if compact_plan:
            lines += [md_plan_table(compact_plan, zh), ""]
        lines += ["```", md_text(data.get("compressed_6_frame_prompt")), "```", ""]

    if data.get("path_notes"):
        rows = path_note_rows(data.get("path_notes") or [])
        lines += [f"## {L['paths']}", "", md_table(["Label", "Path"], rows), ""]

    return "\n".join(lines)



def build_markdown_analysis(data: Dict[str, Any], seed: Dict[str, Any], project: Path) -> str:
    """Case-analysis markdown: strategy, structure, style, and evidence."""
    zh = has_cjk(data)
    L = labels(zh)
    case = data.get("case") or {}
    profile = data.get("content_profile") or {}
    title = case.get("title") or seed.get("title") or "Video Reference Case"
    shots = data.get("shots") or []
    lines: List[str] = [f"# {md_text(title)}", "", f"> {md_text(case.get('one_sentence') or '')}", ""]
    lines += [
        "## Package summary" if not zh else "## 案例总览",
        "",
        f"- {L['duration']}: {case.get('original_duration') or seed.get('duration_display') or seed.get('duration') or ''}",
        f"- {L['shots']}: {case.get('effective_shot_count') or len(shots)}",
        f"- {L['asr']}: {case.get('asr_status') or (seed.get('asr_status') or {}).get('message','')}",
        f"- {L['theme']}: {infer_theme(data, seed)}",
        f"- Core reusable value: {md_text(case.get('core_reusable_value') or '')}" if not zh else f"- 核心可复用价值：{md_text(case.get('core_reusable_value') or '')}",
        "",
    ]

    if profile:
        lines += [f"## {L['profile']}", ""]
        for k, v in profile.items():
            if isinstance(v, list):
                v = ", ".join(map(str, v))
            lines.append(f"- **{k}**: {md_text(v)}")
        lines.append("")

    rebuild = data.get("rebuild_judgment") or {}
    if rebuild:
        lines += [f"## {L['rebuild']}", ""]
        if rebuild.get("decision"):
            lines += [md_text(rebuild.get("decision")), ""]
        if rebuild.get("old_problem"):
            lines += ["### Problem / correction" if not zh else "### 问题 / 修正", md_text(rebuild.get("old_problem")), ""]
        if rebuild.get("tags"):
            lines += ["Tags: " + ", ".join(map(str, rebuild.get("tags") or [])), ""]

    chain = data.get("story_chain") or []
    stages = data.get("stages") or []
    if chain or stages:
        lines += [f"## {L['structure']}", ""]
        if data.get("structure_outline"):
            for item in data.get("structure_outline") or []:
                lines.append(f"- {md_text(item)}")
            lines.append("")
        if chain:
            for idx, item in enumerate(chain, 1):
                lines.append(f"{idx}. {md_text(item)}")
            lines.append("")
        if stages:
            rows = [[s.get("name", ""), f"{s.get('start','')}-{s.get('end','')}", s.get("events", ""), s.get("function", "")] for s in stages]
            lines += [md_table(["Stage", "Time", "Events", "Function"], rows), ""]

    style = data.get("style_layer") or {}
    if style:
        lines += [f"## {L['style']}", ""]
        style_sections = [
            ("overall_video_style", "Overall video style" if not zh else "整体视频风格"),
            ("visual_style", "Visual style" if not zh else "画面风格"),
            ("color_light", "Color / light" if not zh else "色彩与光线"),
            ("camera_language", "Camera language" if not zh else "镜头语言"),
            ("editing_rhythm", "Editing rhythm" if not zh else "剪辑节奏"),
            ("sound_subtitle", "Sound / subtitle" if not zh else "声音与字幕"),
        ]
        for key, heading in style_sections:
            if style.get(key):
                lines += [f"### {heading}", md_text(style.get(key)), ""]
        if style.get("reusable_prompt_block"):
            lines += ["### Reusable style prompt" if not zh else "### 可复用风格提示词块", "", "```", md_text(style.get("reusable_prompt_block")), "```", ""]

    strategy = data.get("production_strategy") or {}
    if strategy:
        lines += [f"## {L['strategy']}", ""]
        if strategy.get("remake_angle"):
            lines += [md_text(strategy.get("remake_angle")), ""]
        for key, title in [("must_preserve", "Must preserve" if not zh else "必须保留"), ("can_compress", "Can compress" if not zh else "可以压缩"), ("risks", "Risks" if not zh else "风险")]:
            val = strategy.get(key)
            if val:
                lines += [f"### {title}", ""]
                if isinstance(val, list):
                    for item in val:
                        lines.append(f"- {md_text(item)}")
                else:
                    lines.append(md_text(val))
                lines.append("")

    asr = data.get("asr_summary") or {}
    if asr:
        lines += [f"## {L['asr_summary']}", "", md_text(asr.get("note") or ""), ""]
        rows = [[r.get("id", ""), r.get("time", ""), r.get("text", ""), r.get("visual_cue", "")] for r in asr.get("rows") or []]
        if rows:
            lines += [md_table(["#", "Time", "Text", "Visual cue"], rows), ""]

    if data.get("custom_sections"):
        for section_ in data.get("custom_sections") or []:
            if isinstance(section_, dict):
                lines += [f"## {md_text(section_.get('title') or 'Custom section')}", "", md_text(section_.get("body") or ""), ""]

    if data.get("path_notes"):
        rows = path_note_rows(data.get("path_notes") or [])
        lines += [f"## {L['paths']}", "", md_table(["Label", "Path"], rows), ""]

    return "\n".join(lines).strip() + "\n"


def build_markdown_storyboard(data: Dict[str, Any], seed: Dict[str, Any], project: Path) -> str:
    """Storyboard markdown: one readable production record per shot."""
    zh = has_cjk(data)
    L = labels(zh)
    case = data.get("case") or {}
    title = case.get("title") or seed.get("title") or "Video Reference Case"
    shots = data.get("shots") or []
    lines: List[str] = [f"# {md_text(title)} - {'分镜头脚本' if zh else 'Storyboard Script'}", ""]
    rows = []
    for s in shots:
        rows.append([
            s.get("id", ""),
            f"{s.get('start','')}-{s.get('end','')}s",
            s.get("suggested_duration", ""),
            s.get("priority", ""),
            s.get("title", ""),
            s.get("asset_ref", ""),
            s.get("function_bridge", ""),
        ])
    if rows:
        lines += [md_table(["ID", "Source Time", "Remake Duration", "Priority", "Title", "Asset", "Function"], rows), ""]

    for s in shots:
        lines += [f"## {str(s.get('id','')).zfill(2)} {md_text(s.get('title',''))}", ""]
        lines += [
            f"- Source time: {s.get('start','')}-{s.get('end','')}s",
            f"- Remake duration: {md_text(s.get('suggested_duration',''))}",
            f"- Priority: {md_text(s.get('priority',''))}",
            f"- Asset ref: {md_text(s.get('asset_ref',''))}",
        ]
        for label_key, json_key in [
            (L['subtitle_line'], 'subtitle'),
            (L['visual'], 'visual'),
            (L['action'], 'action_emotion'),
            (L['function'], 'function_bridge'),
            (L['shot_evidence'], 'evidence'),
            (L['sound'], 'sound_design'),
            (L['transition'], 'transition'),
            (L['negative'], 'negative_prompt'),
            (L['notes'], 'generation_notes'),
        ]:
            if s.get(json_key):
                lines += [f"- {label_key}: {md_text(s.get(json_key))}"]
        if s.get("single_shot_prompt"):
            lines += ["", "```", md_text(s.get("single_shot_prompt")), "```"]
        lines.append("")

    assets = derive_assets(data, project, seed)
    if assets:
        lines += ["## Asset mapping" if not zh else "## 素材映射", ""]
        asset_rows = [[a.get("id", ""), a.get("title", ""), a.get("shot_id", ""), a.get("role", ""), a.get("path", "")] for a in assets]
        lines += [md_table(["ID", "Title", "Shot", "Role", "Path"], asset_rows), ""]
    return "\n".join(lines).strip() + "\n"


def build_markdown_prompt_pack(data: Dict[str, Any], seed: Dict[str, Any], project: Path) -> str:
    """Prompt-pack markdown: style prompt, single-shot prompts, scripts, full prompts."""
    zh = has_cjk(data)
    L = labels(zh)
    case = data.get("case") or {}
    title = case.get("title") or seed.get("title") or "Video Reference Case"
    lines: List[str] = [f"# {md_text(title)} - {'提示词包' if zh else 'Prompt Pack'}", ""]

    style = data.get("style_layer") or {}
    if style.get("reusable_prompt_block"):
        lines += ["## Reusable style prompt" if not zh else "## 可复用风格提示词", "", "```", md_text(style.get("reusable_prompt_block")), "```", ""]

    scripts = data.get("seconds_scripts") or {}
    if scripts:
        lines += [f"## {L['seconds']}", ""]
        for key, title_ in [("complete_45_55", L["complete"]), ("complete_45_60", L["complete"]), ("compressed_24_30", L["compressed"] )]:
            if scripts.get(key):
                lines += [f"### {title_}", ""]
                for r in scripts.get(key) or []:
                    lines.append(f"- **{r.get('time','')}**: {md_text(r.get('content',''))}")
                lines.append("")
        for version in scripts.get("custom_versions") or scripts.get("custom_variants") or []:
            if isinstance(version, dict):
                lines += [f"### {md_text(version.get('name') or 'Custom version')}", ""]
                for r in version.get("rows") or []:
                    if isinstance(r, dict):
                        lines.append(f"- **{r.get('time','')}**: {md_text(r.get('content',''))}")
                lines.append("")

    shots = data.get("shots") or []
    if shots:
        lines += ["## Single-shot prompts" if not zh else "## 单镜头提示词", ""]
        for s in shots:
            if s.get("single_shot_prompt"):
                lines += [f"### {str(s.get('id','')).zfill(2)} {md_text(s.get('title',''))}", "", "```", md_text(s.get("single_shot_prompt")), "```", ""]

    full_plan = normalize_plan_entries(data, "full_frame_plan")
    if data.get("full_submission_prompt"):
        lines += [f"## {L['full_prompt']}", ""]
        if full_plan:
            lines += ["### Keyframe function order" if not zh else "### 上传关键帧功能顺序", "", md_plan_table(full_plan, zh), ""]
        lines += ["```", md_text(data.get("full_submission_prompt")), "```", ""]
    compact_plan = compressed_plan_entries(data)
    if data.get("compressed_6_frame_prompt"):
        lines += [f"## {'Compressed functional version' if not zh else '即梦实战压缩版（6张剧情功能帧）'}", ""]
        if compact_plan:
            lines += [md_plan_table(compact_plan, zh), ""]
        lines += ["```", md_text(data.get("compressed_6_frame_prompt")), "```", ""]
    for pack in data.get("prompt_packs") or []:
        if isinstance(pack, dict):
            lines += [f"## {md_text(pack.get('title') or pack.get('name') or 'Prompt Pack')}", "", "```", md_text(pack.get("prompt") or pack.get("content") or pack), "```", ""]

    return "\n".join(lines).strip() + "\n"


def build_markdown_bundle(data: Dict[str, Any], seed: Dict[str, Any], project: Path) -> Dict[str, str]:
    """Return 1-3 markdown files. Default is three focused files."""
    return {
        "01-case-analysis.md": build_markdown_analysis(data, seed, project),
        "02-shot-storyboard.md": build_markdown_storyboard(data, seed, project),
        "03-prompt-pack.md": build_markdown_prompt_pack(data, seed, project),
    }

# ---------- main ----------

def main() -> int:
    ap = argparse.ArgumentParser(description="render analyzed video-reference case")
    ap.add_argument("--project", required=True)
    ap.add_argument("--analysis-json", required=True)
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--md-mode", choices=["auto", "one", "three"], default="three", help="write one consolidated md file or three focused md files")
    ap.add_argument("--skip-excel", action="store_true", help="skip storyboard-script.xlsx export")
    ap.add_argument("--skip-report-images", action="store_true", help="skip dense PNG report-image export")
    args = ap.parse_args()

    project = Path(args.project).expanduser().resolve()
    analysis_path = Path(args.analysis_json).expanduser().resolve()
    report_root = Path(args.out_dir).expanduser().resolve() if args.out_dir else project / "report"
    report_root.mkdir(parents=True, exist_ok=True)
    report_dir = report_root / "html"
    report_dir.mkdir(parents=True, exist_ok=True)
    md_dir = report_root / "md"
    md_dir.mkdir(parents=True, exist_ok=True)
    report_json_dir = report_root / "json"
    report_json_dir.mkdir(parents=True, exist_ok=True)

    data = load_json(analysis_path)
    seed = load_json(find_project_file(project, "case_seed.json"), {})

    html_out = report_dir / "case-report.html"
    xlsx_out = report_root / "storyboard-script.xlsx"

    html_out.write_text(build_html(data, seed, project, report_dir), encoding="utf-8")
    html_sequence = build_html_sequence(data, seed, project, report_dir)
    for page_path, content in html_sequence.items():
        Path(page_path).write_text(content, encoding="utf-8")

    markdown_files: Dict[str, str] = {}
    if args.md_mode == "one":
        md_out = md_dir / "case-report.md"
        md_out.write_text(build_markdown(data, seed, project), encoding="utf-8")
        markdown_files["case_report"] = md_out.as_posix()
    else:
        for filename, content in build_markdown_bundle(data, seed, project).items():
            out = md_dir / filename
            out.write_text(content, encoding="utf-8")
            markdown_files[Path(filename).stem] = out.as_posix()

    # Do not emit prompt .txt files in report root by default.
    # full_prompt_out = report_root / "full-submission-prompt.txt"
    # compact_prompt_out = report_root / "compressed-6-frame-prompt.txt"
    # full_prompt_out.write_text(str(data.get("full_submission_prompt") or ""), encoding="utf-8")
    # compact_prompt_out.write_text(str(data.get("compressed_6_frame_prompt") or ""), encoding="utf-8")
    prompt_files: Dict[str, str] = {}

    excel_result: Dict[str, Any] = {}
    if not args.skip_excel:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from export_storyboard_excel import export_storyboard_xlsx
        output_paths = {
            "HTML case report": html_out.as_posix(),
            **{f"HTML sequence - {Path(path).name}": path for path in html_sequence},
            **{f"Markdown - {k}": v for k, v in markdown_files.items()},
            **{f"Prompt - {k}": v for k, v in prompt_files.items()},
        }
        excel_result = export_storyboard_xlsx(project, data, seed, xlsx_out, output_paths)

    report_image_result: Dict[str, Any] = {}
    # Do not generate report/images by default for new projects.
    # if not args.skip_report_images:
    #     sys.path.insert(0, str(Path(__file__).resolve().parent))
    #     from export_report_images import export_report_images
    #     report_image_result = export_report_images(project, data, seed, report_root / "images")

    result = {
        "html": html_out.as_posix(),
        "html_sequence_entry": next(iter(html_sequence.keys()), ""),
        "html_pages": list(html_sequence.keys()),
        "markdown_files": markdown_files,
        "excel_storyboard": excel_result.get("excel_storyboard", "") if excel_result else "",
        "excel_sheets": excel_result.get("sheets", []) if excel_result else [],
        "report_images_dir": report_image_result.get("report_images_dir", "") if report_image_result else "",
        "report_images": report_image_result.get("report_images", []) if report_image_result else [],
        "prompt_files": prompt_files,
        "theme": infer_theme(data, seed),
        "shot_count": len(data.get("shots") or []),
    }
    manifest_out = report_json_dir / "case-manifest.json"
    result["manifest"] = manifest_out.as_posix()
    manifest_out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
