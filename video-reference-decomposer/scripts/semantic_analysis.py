#!/usr/bin/env python3
"""Create a content-grounded final analysis.json from prepared video evidence.

This script uses a multimodal chat-completions endpoint to turn prepared frames,
draft shot timings, optional subtitles, and contact sheets into a semantically
grounded analysis.json. Unlike draft_analysis.py, this step is intended to
produce the final content that HTML/Markdown/Excel renderers consume.
"""
from __future__ import annotations

import argparse
import base64
import csv
import io
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence

try:
    from PIL import Image
except Exception:  # pragma: no cover - optional at runtime
    Image = None

WORK_DIR_NAME = "_work"
DEFAULT_MODEL = "gpt-4.1-mini"


def load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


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


def has_cjk(text: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", text or ""))


def choose_language(seed: Dict[str, Any], requested: str) -> str:
    requested = (requested or "auto").lower()
    if requested != "auto":
        return requested
    pref = str(seed.get("preferred_language") or "").lower()
    if pref and pref != "auto":
        return pref
    title = str(seed.get("title") or "")
    return "zh" if has_cjk(title) else "en"


def normalize_base_url(base_url: str) -> str:
    base = (base_url or os.getenv("OPENAI_BASE_URL") or "https://api.openai.com/v1").strip().rstrip("/")
    if not base.endswith("/v1") and "/v1/" not in base:
        base += "/v1"
    return base


def require_api_key() -> str:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        raise SystemExit(
            "semantic analysis requires OPENAI_API_KEY. "
            "Set the API key, or explicitly use --accept-draft-as-final if you intentionally want a template scaffold."
        )
    return key


def maybe_float(value: Any) -> Optional[float]:
    try:
        return float(value)
    except Exception:
        return None


def fmt_time(value: Any) -> str:
    try:
        return f"{float(value):.2f}"
    except Exception:
        return str(value or "")


def clock_to_seconds(s: str) -> Optional[float]:
    s = s.strip().replace(",", ".")
    m = re.match(r"(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)", s)
    if not m:
        return None
    h = int(m.group(1) or 0)
    mi = int(m.group(2))
    sec = float(m.group(3))
    return h * 3600 + mi * 60 + sec


def parse_srt(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8", errors="ignore")
    blocks = re.split(r"\n\s*\n", text.strip())
    rows: List[Dict[str, Any]] = []
    for block in blocks:
        lines = [x.strip() for x in block.splitlines() if x.strip()]
        if not lines:
            continue
        time_line = ""
        for line in lines[:3]:
            if "-->" in line:
                time_line = line
                break
        if not time_line:
            continue
        left, right = [x.strip() for x in time_line.split("-->", 1)]
        start = clock_to_seconds(left)
        end = clock_to_seconds(right)
        if start is None or end is None:
            continue
        text_lines = [x for x in lines if x != time_line and not re.fullmatch(r"\d+", x)]
        rows.append({"start": start, "end": end, "text": " ".join(text_lines).strip()})
    return rows


def find_srt(project: Path, seed: Dict[str, Any]) -> Optional[Path]:
    srt_rel = str(seed.get("srt") or "").strip()
    if srt_rel:
        p = project / srt_rel
        if p.exists():
            return p
    asr_dir = find_project_file(project, "analysis", "asr")
    if asr_dir.exists():
        for p in sorted(asr_dir.glob("*.srt")):
            return p
    return None


def overlap_text(rows: Sequence[Dict[str, Any]], start: float, end: float, max_chars: int = 160) -> str:
    hits: List[str] = []
    for row in rows:
        row_start = maybe_float(row.get("start"))
        row_end = maybe_float(row.get("end"))
        if row_start is None or row_end is None:
            continue
        if row_end > start and row_start < end:
            text = str(row.get("text") or "").strip()
            if text:
                hits.append(text)
    text = re.sub(r"\s+", " ", " ".join(hits)).strip()
    if len(text) > max_chars:
        text = text[:max_chars].rstrip() + "..."
    return text


def primary_frame_rows(project: Path) -> List[Dict[str, Any]]:
    rows = read_csv(find_project_file(project, "analysis", "csv", "frame-index.csv"))
    out: List[Dict[str, Any]] = []
    for row in rows:
        timestamp = maybe_float(row.get("timestamp"))
        if timestamp is None:
            continue
        out.append({
            "timestamp": timestamp,
            "relative_path": row.get("relative_path") or "",
            "path": row.get("path") or "",
            "kind": row.get("kind") or "",
        })
    return out


def rows_in_range(rows: Sequence[Dict[str, Any]], start: float, end: float) -> List[Dict[str, Any]]:
    return [row for row in rows if start <= float(row.get("timestamp") or 0.0) <= end]


def nearest_row(rows: Sequence[Dict[str, Any]], target: float) -> Optional[Dict[str, Any]]:
    if not rows:
        return None
    return min(rows, key=lambda row: abs(float(row.get("timestamp") or 0.0) - target))


def pick_shot_frames(frame_rows: Sequence[Dict[str, Any]], start: float, end: float) -> List[Dict[str, Any]]:
    subset = rows_in_range(frame_rows, start, end)
    picks: List[Dict[str, Any]] = []
    for target in (start + (end - start) * 0.25, start + (end - start) * 0.65):
        row = nearest_row(subset or frame_rows, target)
        if row and all((row.get("relative_path") or row.get("path")) != (x.get("relative_path") or x.get("path")) for x in picks):
            picks.append(row)
    if not picks:
        row = nearest_row(frame_rows, start + (end - start) / 2)
        if row:
            picks.append(row)
    return picks[:2]


def resolve_path(project: Path, maybe_path: str) -> Path:
    p = Path(str(maybe_path or ""))
    if p.is_absolute():
        return p
    direct = project / p
    if direct.exists():
        return direct
    work = project / WORK_DIR_NAME / p
    return work if work.exists() else direct


def image_to_data_url(path: Path, max_side: int = 768, quality: int = 72) -> str:
    suffix = path.suffix.lower()
    mime = "image/png" if suffix == ".png" else "image/jpeg"
    if Image is not None:
        with Image.open(path) as img:
            if img.mode not in ("RGB", "L"):
                img = img.convert("RGB")
            img.thumbnail((max_side, max_side))
            buf = io.BytesIO()
            fmt = "PNG" if mime == "image/png" else "JPEG"
            save_kwargs = {"format": fmt}
            if fmt == "JPEG":
                save_kwargs.update({"quality": quality, "optimize": True})
            img.save(buf, **save_kwargs)
            payload = buf.getvalue()
    else:  # pragma: no cover - PIL is expected but this keeps runtime simple
        payload = path.read_bytes()
    return f"data:{mime};base64," + base64.b64encode(payload).decode("ascii")


def extract_json_block(text: str) -> Dict[str, Any]:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, flags=re.S | re.I)
    if fence:
        text = fence.group(1)
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("model response did not contain a JSON object")
    return json.loads(text[start:end + 1])


def chat_completion_json(
    *,
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_text: str,
    image_items: Sequence[Dict[str, str]],
) -> Dict[str, Any]:
    content: List[Dict[str, Any]] = [{"type": "text", "text": user_text}]
    for item in image_items:
        content.append({"type": "text", "text": f"[{item['label']}]"})
        content.append({"type": "image_url", "image_url": {"url": item["url"]}})
    payload = {
        "model": model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": content},
        ],
    }
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        normalize_base_url(base_url) + "/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="ignore")
        raise SystemExit(f"semantic analysis API request failed: HTTP {exc.code}\n{detail}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"semantic analysis API request failed: {exc}") from exc
    data = json.loads(raw)
    try:
        content_out = data["choices"][0]["message"]["content"]
    except Exception as exc:
        raise SystemExit(f"semantic analysis API returned an unexpected payload: {raw[:2000]}") from exc
    if isinstance(content_out, list):
        text = "\n".join(str(part.get("text") or "") for part in content_out if isinstance(part, dict))
    else:
        text = str(content_out or "")
    try:
        return extract_json_block(text)
    except Exception as exc:
        raise SystemExit(f"semantic analysis API returned non-JSON content:\n{text[:3000]}") from exc


def default_negative(lang: str) -> str:
    return (
        "避免人物改脸、场景漂移、凭空添加物体、无依据的广告化包装或电影化滤镜。"
        if lang.startswith("zh")
        else "Avoid character redesign, scene drift, invented props, ad-like polish, or unrelated cinematic grading."
    )


def fallback_single_shot_prompt(lang: str, shot: Dict[str, Any]) -> str:
    if lang.startswith("zh"):
        return (
            f"参考 {shot.get('asset_ref')}，保留原视频里 {shot.get('subject') or '主体'} 的外观与场景连续性，"
            f"用 {shot.get('shot_type') or '对应景别'} 展现 {shot.get('visual') or '画面动作'}，"
            f"动作重点是 {shot.get('action_emotion') or '信息推进'}，避免风格漂移。"
        )
    return (
        f"Use {shot.get('asset_ref')} as reference. Keep the same {shot.get('subject') or 'subject'} and setting continuity, "
        f"show {shot.get('visual') or 'the visible action'} with {shot.get('shot_type') or 'matching shot grammar'}, "
        f"focus on {shot.get('action_emotion') or 'the key information change'}, and avoid style drift."
    )


def fallback_seconds_script(lang: str, shots: Sequence[Dict[str, Any]], compressed: bool) -> List[Dict[str, str]]:
    picked = [shot for shot in shots if shot.get("priority") == "must_keep"]
    if not picked:
        picked = list(shots)
    if compressed:
        step = max(1, round(len(picked) / min(len(picked), 6)))
        picked = picked[::step][:6]
    else:
        step = max(1, round(len(picked) / min(len(picked), 12)))
        picked = picked[::step][:12]
    total = 30 if compressed else 55
    slot = max(2, round(total / max(1, len(picked))))
    rows: List[Dict[str, str]] = []
    cursor = 0
    for shot in picked:
        end = min(total, cursor + slot)
        if lang.startswith("zh"):
            content = f"{shot.get('title')}: {shot.get('visual') or shot.get('function_bridge') or shot.get('action_emotion')}"
        else:
            content = f"{shot.get('title')}: {shot.get('visual') or shot.get('function_bridge') or shot.get('action_emotion')}"
        rows.append({"time": f"{cursor}-{end}s", "content": content})
        cursor = end
        if cursor >= total:
            break
    return rows


def spread_ids(total: int, cap: int) -> List[int]:
    if total <= 0:
        return []
    if total <= cap:
        return list(range(1, total + 1))
    out = sorted(set(round(i * (total - 1) / max(1, cap - 1)) + 1 for i in range(cap)))
    if 1 not in out:
        out.insert(0, 1)
    if total not in out:
        out.append(total)
    return sorted(out[:cap])


def build_frame_plan(shots: Sequence[Dict[str, Any]], ids: Sequence[int]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    for idx in ids:
        if idx < 1 or idx > len(shots):
            continue
        shot = shots[idx - 1]
        out.append({
            "asset_ref": shot.get("asset_ref") or f"image {idx}",
            "shot_ids": [idx],
            "label": shot.get("title") or f"shot {idx}",
            "time": f"{fmt_time(shot.get('start'))}-{fmt_time(shot.get('end'))}s",
        })
    return out


def default_compressed_ids(shots: Sequence[Dict[str, Any]]) -> List[int]:
    keep = [int(shot.get("id") or 0) for shot in shots if str(shot.get("priority") or "") == "must_keep"]
    if len(keep) >= 6:
        return keep[:6]
    spread = spread_ids(len(shots), 6)
    for sid in spread:
        if sid not in keep:
            keep.append(sid)
        if len(keep) >= 6:
            break
    return sorted(set(x for x in keep if x > 0))


def batch_shots(shots: Sequence[Dict[str, Any]], batch_size: int) -> List[List[Dict[str, Any]]]:
    return [list(shots[i:i + batch_size]) for i in range(0, len(shots), batch_size)]


def shot_batch_prompt(lang: str, seed: Dict[str, Any], batch_inputs: Sequence[Dict[str, Any]]) -> str:
    language_name = "Chinese" if lang.startswith("zh") else "English"
    return (
        f"Analyze the supplied video evidence and return JSON only.\n"
        f"Write every natural-language field in {language_name}.\n"
        f"This is a real video decomposition task, not a template. Do not use generic labels such as "
        f"'short video reference case', 'hook/setup/payoff' without concrete subject matter, or writing instructions like "
        f"'describe the subject clearly'.\n\n"
        f"Video metadata:\n{json.dumps({'title': seed.get('title'), 'duration': seed.get('duration'), 'source_platform': seed.get('source_platform')}, ensure_ascii=False, indent=2)}\n\n"
        f"Shots to analyze:\n{json.dumps(batch_inputs, ensure_ascii=False, indent=2)}\n\n"
        f"For each shot, ground the result in the supplied frames and any subtitle snippet. If the subtitle is uncertain, leave it blank or prefix with 'approx:'.\n"
        f"Return this JSON schema exactly:\n"
        "{\n"
        '  "shots": [\n'
        "    {\n"
        '      "id": 1,\n'
        '      "title": "content-specific shot title",\n'
        '      "priority": "must_keep | recommended | optional",\n'
        '      "subtitle": "",\n'
        '      "visual": "what is concretely visible in this shot",\n'
        '      "action_emotion": "what changes and what feeling/value it creates",\n'
        '      "function_bridge": "why this shot exists and how it connects onward",\n'
        '      "evidence": "brief grounding note based on the supplied frames",\n'
        '      "sound_design": "sound or subtitle behavior if relevant",\n'
        '      "transition": "transition style into or out of the shot",\n'
        '      "negative_prompt": "what generation should avoid",\n'
        '      "generation_notes": "model or production caveats",\n'
        '      "beat": "what the beat must accomplish",\n'
        '      "shot_type": "shot grammar",\n'
        '      "shot_size": "CU/MS/WS etc if inferable",\n'
        '      "framing": "framing note",\n'
        '      "camera_angle": "camera angle",\n'
        '      "camera_movement": "camera movement",\n'
        '      "lens": "lens feel",\n'
        '      "scene": "scene or location name",\n'
        '      "subject": "actual subject/product/person/animal/object",\n'
        '      "blocking": "subject movement or staging",\n'
        '      "composition": "composition or layer note",\n'
        '      "lighting": "lighting/color note",\n'
        '      "single_shot_prompt": "content-grounded image-to-video prompt"\n'
        "    }\n"
        "  ]\n"
        "}\n"
    )


def global_prompt(
    lang: str,
    seed: Dict[str, Any],
    shot_summaries: Sequence[Dict[str, Any]],
    subtitle_rows: Sequence[Dict[str, Any]],
) -> str:
    language_name = "Chinese" if lang.startswith("zh") else "English"
    subtitle_payload = [
        {"id": item.get("id"), "time": item.get("time"), "text": item.get("text"), "visual_cue": item.get("visual_cue")}
        for item in subtitle_rows[:18]
    ]
    return (
        f"Create the final high-level analysis JSON for a real video decomposition task.\n"
        f"Write every natural-language field in {language_name}.\n"
        f"Use the contact sheets plus the shot summaries below. Do not output generic content such as 'short video reference case', "
        f"'auto-inferred from title/platform', or placeholder writing instructions.\n"
        f"Identify the actual video type, subject, narrative/functional line, and visual style from the evidence.\n\n"
        f"Video seed:\n{json.dumps(seed, ensure_ascii=False, indent=2)}\n\n"
        f"Shot summaries:\n{json.dumps(shot_summaries, ensure_ascii=False, indent=2)}\n\n"
        f"Subtitle evidence:\n{json.dumps(subtitle_payload, ensure_ascii=False, indent=2)}\n\n"
        f"Return JSON only with this schema:\n"
        "{\n"
        '  "case": {"video_type": "", "one_sentence": "", "core_reusable_value": ""},\n'
        '  "content_profile": {"content_type": "", "story_mode": "", "production_goal": "", "target_platform": "", "mood_keywords": [], "audience_takeaway": ""},\n'
        '  "report_theme": {"name": "editorial|warm|cool|dark|tech|documentary|nature|luxury|cute|minimal", "rationale": ""},\n'
        '  "rebuild_judgment": {"decision": "", "old_problem": "", "tags": []},\n'
        '  "structure_title": "",\n'
        '  "structure_outline": [],\n'
        '  "story_chain": [],\n'
        '  "stages": [{"name": "", "start": 0.0, "end": 0.0, "events": "", "function": ""}],\n'
        '  "style_layer": {"overall_video_style": "", "visual_style": "", "color_light": "", "camera_language": "", "editing_rhythm": "", "sound_subtitle": "", "reusable_prompt_block": ""},\n'
        '  "production_strategy": {"remake_angle": "", "must_preserve": [], "can_compress": [], "risks": []},\n'
        '  "asr_summary": {"note": "", "rows": []},\n'
        '  "seconds_scripts": {"complete_45_55": [], "compressed_24_30": [], "custom_versions": []},\n'
        '  "full_frame_ids": [],\n'
        '  "compressed_frame_ids": [],\n'
        '  "full_submission_prompt": "",\n'
        '  "compressed_6_frame_prompt": "",\n'
        '  "custom_sections": []\n'
        "}\n"
        "Rules:\n"
        "- full_frame_ids should reference the most important 8-10 shots for the long prompt.\n"
        "- compressed_frame_ids should reference the best <=6 functional frames for the short prompt.\n"
        "- seconds_scripts rows must describe actual content from the video, not template guidance.\n"
        "- If subtitles are unavailable, say so clearly instead of inventing dialogue.\n"
    )


def merge_shot_result(
    draft_shot: Dict[str, Any],
    model_shot: Dict[str, Any],
    frame_refs: Sequence[str],
    lang: str,
) -> Dict[str, Any]:
    start = maybe_float(draft_shot.get("start")) or 0.0
    end = maybe_float(draft_shot.get("end")) or max(start + 0.1, maybe_float(draft_shot.get("end")) or 0.1)
    evidence = ", ".join(x for x in frame_refs if x)
    model_evidence = str(model_shot.get("evidence") or "").strip()
    if evidence:
        evidence = f"{evidence}; source {start:.2f}-{end:.2f}s" + (f"; {model_evidence}" if model_evidence else "")
    else:
        evidence = model_evidence or f"source {start:.2f}-{end:.2f}s"
    merged = dict(draft_shot)
    merged.update({
        "title": str(model_shot.get("title") or draft_shot.get("title") or "").strip(),
        "priority": str(model_shot.get("priority") or draft_shot.get("priority") or "recommended").strip(),
        "subtitle": str(model_shot.get("subtitle") or draft_shot.get("subtitle") or "").strip(),
        "visual": str(model_shot.get("visual") or draft_shot.get("visual") or "").strip(),
        "action_emotion": str(model_shot.get("action_emotion") or draft_shot.get("action_emotion") or "").strip(),
        "function_bridge": str(model_shot.get("function_bridge") or draft_shot.get("function_bridge") or "").strip(),
        "evidence": evidence,
        "sound_design": str(model_shot.get("sound_design") or draft_shot.get("sound_design") or "").strip(),
        "transition": str(model_shot.get("transition") or draft_shot.get("transition") or "").strip(),
        "negative_prompt": str(model_shot.get("negative_prompt") or default_negative(lang)).strip(),
        "generation_notes": str(model_shot.get("generation_notes") or draft_shot.get("generation_notes") or "").strip(),
        "beat": str(model_shot.get("beat") or draft_shot.get("beat") or "").strip(),
        "shot_type": str(model_shot.get("shot_type") or draft_shot.get("shot_type") or "").strip(),
        "shot_size": str(model_shot.get("shot_size") or draft_shot.get("shot_size") or "").strip(),
        "framing": str(model_shot.get("framing") or draft_shot.get("framing") or "").strip(),
        "camera_angle": str(model_shot.get("camera_angle") or draft_shot.get("camera_angle") or "").strip(),
        "camera_movement": str(model_shot.get("camera_movement") or draft_shot.get("camera_movement") or "").strip(),
        "lens": str(model_shot.get("lens") or draft_shot.get("lens") or "").strip(),
        "scene": str(model_shot.get("scene") or draft_shot.get("scene") or "").strip(),
        "subject": str(model_shot.get("subject") or draft_shot.get("subject") or "").strip(),
        "blocking": str(model_shot.get("blocking") or draft_shot.get("blocking") or "").strip(),
        "composition": str(model_shot.get("composition") or draft_shot.get("composition") or "").strip(),
        "lighting": str(model_shot.get("lighting") or draft_shot.get("lighting") or "").strip(),
    })
    merged["single_shot_prompt"] = str(model_shot.get("single_shot_prompt") or "").strip() or fallback_single_shot_prompt(lang, merged)
    return merged


def summarize_shot_for_global(shot: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": shot.get("id"),
        "title": shot.get("title"),
        "start": shot.get("start"),
        "end": shot.get("end"),
        "priority": shot.get("priority"),
        "subtitle": shot.get("subtitle"),
        "visual": shot.get("visual"),
        "action_emotion": shot.get("action_emotion"),
        "function_bridge": shot.get("function_bridge"),
        "scene": shot.get("scene"),
        "subject": shot.get("subject"),
        "shot_type": shot.get("shot_type"),
    }


def normalize_seconds_scripts(lang: str, shots: Sequence[Dict[str, Any]], raw: Dict[str, Any]) -> Dict[str, Any]:
    complete = raw.get("complete_45_55") if isinstance(raw, dict) else None
    compressed = raw.get("compressed_24_30") if isinstance(raw, dict) else None
    custom_versions = raw.get("custom_versions") if isinstance(raw, dict) else []
    if not isinstance(complete, list) or not complete:
        complete = fallback_seconds_script(lang, shots, compressed=False)
    if not isinstance(compressed, list) or not compressed:
        compressed = fallback_seconds_script(lang, shots, compressed=True)
    if not isinstance(custom_versions, list):
        custom_versions = []
    return {
        "complete_45_55": complete,
        "compressed_24_30": compressed,
        "custom_versions": custom_versions,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="create content-grounded final analysis for a prepared video project")
    ap.add_argument("--project", required=True)
    ap.add_argument("--draft-json", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--language", default="auto")
    ap.add_argument("--model", default=os.getenv("OPENAI_MODEL") or DEFAULT_MODEL)
    ap.add_argument("--base-url", default=os.getenv("OPENAI_BASE_URL") or "")
    ap.add_argument("--batch-size", type=int, default=5)
    args = ap.parse_args()

    project = Path(args.project).expanduser().resolve()
    out = Path(args.out).expanduser().resolve()
    draft_path = Path(args.draft_json).expanduser().resolve() if args.draft_json else find_project_file(project, "json", "analysis_draft.json")
    if not draft_path.exists():
        raise SystemExit(f"draft analysis json not found: {draft_path}")

    api_key = require_api_key()
    base_url = normalize_base_url(args.base_url)

    seed = load_json(find_project_file(project, "case_seed.json"), {}) or {}
    draft = load_json(draft_path, {}) or {}
    frame_rows = primary_frame_rows(project)
    if not frame_rows:
        raise SystemExit("frame index not found; run prepare_case.py first")
    shots = list(draft.get("shots") or [])
    if not shots:
        raise SystemExit("draft shots are missing; run draft_analysis.py first")

    lang = choose_language(seed, args.language)
    srt_path = find_srt(project, seed)
    srt_rows = parse_srt(srt_path) if srt_path else []

    shot_frame_map: Dict[int, List[Dict[str, Any]]] = {}
    shot_inputs: List[Dict[str, Any]] = []
    for shot in shots:
        sid = int(shot.get("id") or len(shot_inputs) + 1)
        start = maybe_float(shot.get("start")) or 0.0
        end = maybe_float(shot.get("end")) or max(start + 0.1, start)
        frame_items = pick_shot_frames(frame_rows, start, end)
        shot_frame_map[sid] = frame_items
        shot_inputs.append({
            "id": sid,
            "start": round(start, 2),
            "end": round(end, 2),
            "suggested_duration": shot.get("suggested_duration") or "",
            "subtitle_hint": overlap_text(srt_rows, start, end),
            "asset_ref": shot.get("asset_ref") or f"image {sid}",
            "frame_labels": [
                {
                    "label": f"shot_{sid}_frame_{idx + 1}",
                    "relative_path": item.get("relative_path") or item.get("path") or "",
                    "timestamp": round(float(item.get("timestamp") or 0.0), 2),
                }
                for idx, item in enumerate(frame_items)
            ],
        })

    system_prompt = (
        "You are a senior video-reference decomposition analyst. "
        "Ground every statement in the supplied images, timings, and subtitle evidence. "
        "Do not write templates, generic placeholders, or meta-writing instructions. "
        "Return valid JSON only."
    )

    semantic_shots: Dict[int, Dict[str, Any]] = {}
    for batch in batch_shots(shot_inputs, max(1, args.batch_size)):
        images: List[Dict[str, str]] = []
        for shot in batch:
            for idx, frame_item in enumerate(shot_frame_map.get(int(shot["id"]), []), 1):
                rel_path = str(frame_item.get("relative_path") or frame_item.get("path") or "")
                path = resolve_path(project, rel_path)
                if path.exists():
                    images.append({
                        "label": f"shot_{shot['id']}_frame_{idx}",
                        "url": image_to_data_url(path),
                    })
        result = chat_completion_json(
            base_url=base_url,
            api_key=api_key,
            model=args.model,
            system_prompt=system_prompt,
            user_text=shot_batch_prompt(lang, seed, batch),
            image_items=images,
        )
        for item in result.get("shots") or []:
            try:
                semantic_shots[int(item.get("id"))] = item
            except Exception:
                continue

    merged_shots: List[Dict[str, Any]] = []
    for shot in shots:
        sid = int(shot.get("id") or len(merged_shots) + 1)
        frame_refs = [str(item.get("relative_path") or item.get("path") or "") for item in shot_frame_map.get(sid, [])]
        merged = merge_shot_result(shot, semantic_shots.get(sid, {}), frame_refs, lang)
        merged_shots.append(merged)

    global_images: List[Dict[str, str]] = []
    for label, rel_path in (
        ("timeline_contact_sheet", seed.get("frame_contact_sheet") or ""),
        ("scene_contact_sheet", seed.get("scene_contact_sheet") or ""),
    ):
        path = resolve_path(project, str(rel_path))
        if rel_path and path.exists():
            global_images.append({"label": label, "url": image_to_data_url(path, max_side=1280, quality=68)})
    for sid in spread_ids(len(merged_shots), 10):
        for idx, frame_item in enumerate(shot_frame_map.get(sid, [])[:1], 1):
            rel_path = str(frame_item.get("relative_path") or frame_item.get("path") or "")
            path = resolve_path(project, rel_path)
            if path.exists():
                global_images.append({"label": f"story_shot_{sid}_{idx}", "url": image_to_data_url(path)})

    subtitle_payload = []
    for shot in merged_shots:
        subtitle = str(shot.get("subtitle") or "").strip()
        if subtitle:
            subtitle_payload.append({
                "id": shot.get("id"),
                "time": f"{fmt_time(shot.get('start'))}-{fmt_time(shot.get('end'))}s",
                "text": subtitle,
                "visual_cue": shot.get("title") or "",
            })

    global_result = chat_completion_json(
        base_url=base_url,
        api_key=api_key,
        model=args.model,
        system_prompt=system_prompt,
        user_text=global_prompt(lang, seed, [summarize_shot_for_global(x) for x in merged_shots], subtitle_payload),
        image_items=global_images,
    )

    full_ids = [int(x) for x in (global_result.get("full_frame_ids") or []) if isinstance(x, (int, float, str)) and str(x).isdigit()]
    compressed_ids = [int(x) for x in (global_result.get("compressed_frame_ids") or []) if isinstance(x, (int, float, str)) and str(x).isdigit()]
    full_ids = [x for x in full_ids if 1 <= x <= len(merged_shots)] or spread_ids(len(merged_shots), 10)
    compressed_ids = [x for x in compressed_ids if 1 <= x <= len(merged_shots)] or default_compressed_ids(merged_shots)

    assets: List[Dict[str, Any]] = []
    for shot in merged_shots:
        sid = int(shot.get("id") or len(assets) + 1)
        first_frame = shot_frame_map.get(sid, [{}])[0] if shot_frame_map.get(sid) else {}
        assets.append({
            "id": sid,
            "title": shot.get("title") or f"shot {sid}",
            "path": first_frame.get("relative_path") or first_frame.get("path") or "",
            "shot_id": sid,
            "role": shot.get("visual") or "",
        })

    final_analysis = {
        "case": {
            "title": seed.get("title") or draft.get("case", {}).get("title") or "video reference case",
            "source_platform": seed.get("source_platform") or draft.get("case", {}).get("source_platform") or "unknown",
            "video_type": str(((global_result.get("case") or {}).get("video_type")) or ((draft.get("case") or {}).get("video_type")) or "").strip(),
            "original_duration": round(float(seed.get("duration") or (draft.get("case") or {}).get("original_duration") or 0.0), 2),
            "effective_shot_count": len(merged_shots),
            "asr_status": str(((global_result.get("asr_summary") or {}).get("note")) or ((draft.get("case") or {}).get("asr_status")) or "").strip(),
            "outputs": ["html", "1-3 markdown files", "standard Excel storyboard", "shot clips", "prompt pack", "keyframe assets"],
            "one_sentence": str(((global_result.get("case") or {}).get("one_sentence")) or "").strip(),
            "core_reusable_value": str(((global_result.get("case") or {}).get("core_reusable_value")) or "").strip(),
        },
        "content_profile": global_result.get("content_profile") or {},
        "report_theme": global_result.get("report_theme") or {"name": "editorial", "rationale": ""},
        "rebuild_judgment": global_result.get("rebuild_judgment") or {},
        "structure_title": str(global_result.get("structure_title") or "").strip(),
        "structure_outline": global_result.get("structure_outline") or [],
        "story_chain": global_result.get("story_chain") or [],
        "stages": global_result.get("stages") or [],
        "style_layer": global_result.get("style_layer") or {},
        "production_strategy": global_result.get("production_strategy") or {},
        "asr_summary": {
            "note": str(((global_result.get("asr_summary") or {}).get("note")) or "").strip(),
            "rows": (global_result.get("asr_summary") or {}).get("rows") or subtitle_payload,
        },
        "shots": merged_shots,
        "assets": assets,
        "seconds_scripts": normalize_seconds_scripts(lang, merged_shots, global_result.get("seconds_scripts") or {}),
        "full_frame_ids": full_ids,
        "compressed_frame_ids": compressed_ids,
        "full_frame_plan": build_frame_plan(merged_shots, full_ids),
        "compressed_frame_plan": build_frame_plan(merged_shots, compressed_ids),
        "full_submission_prompt": str(global_result.get("full_submission_prompt") or "").strip(),
        "compressed_6_frame_prompt": str(global_result.get("compressed_6_frame_prompt") or "").strip(),
        "custom_sections": global_result.get("custom_sections") or [],
        "path_notes": [
            {"label": "project", "path": project.as_posix()},
            {"label": "source video", "path": seed.get("source_video_project") or seed.get("source_video_original") or ""},
            {"label": "contact sheet", "path": seed.get("frame_contact_sheet") or ""},
            {"label": "frame index", "path": seed.get("frame_index") or "analysis/csv/frame-index.csv"},
            {"label": "scene candidates", "path": seed.get("scene_cuts") or "analysis/csv/scene-cuts.csv"},
        ],
    }

    write_json(out, final_analysis)
    debug_out = out.with_name("semantic_analysis_debug.json")
    write_json(debug_out, {
        "model": args.model,
        "base_url": base_url,
        "shot_inputs": shot_inputs,
        "semantic_shots": semantic_shots,
        "global_result": global_result,
    })
    print(json.dumps({
        "analysis_json": out.as_posix(),
        "debug_json": debug_out.as_posix(),
        "shot_count": len(merged_shots),
        "language": lang,
        "model": args.model,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
