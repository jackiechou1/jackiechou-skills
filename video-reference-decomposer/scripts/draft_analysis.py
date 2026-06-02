#!/usr/bin/env python3
"""Create an adaptive starter analysis.json for any prepared video project.

This script is deterministic and conservative. It turns frame indexes, scene
candidates, metadata, and optional SRT/transcript material into a complete
analysis draft that can always render. ChatGPT should refine the semantic
content after visually inspecting the contact sheet.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

THEMES = {"auto", "editorial", "warm", "cool", "dark", "tech", "documentary", "nature", "luxury", "cute", "minimal"}
WORK_DIR_NAME = "_work"


def load_json(path: Path, default: Any = None) -> Any:
    if not path.exists():
        return default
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


def fmt(x: float) -> str:
    return f"{float(x):.2f}"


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
    if not path or not path.exists():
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


def find_first_srt(project: Path, seed: Dict[str, Any]) -> Optional[Path]:
    if seed.get("srt"):
        p = project / str(seed["srt"])
        if p.exists():
            return p
    asr_dir = find_project_file(project, "04-asr")
    for p in sorted(asr_dir.glob("*.srt")):
        return p
    return None


def overlap_text(srt_rows: List[Dict[str, Any]], start: float, end: float, max_chars: int = 110) -> str:
    hits = []
    for r in srt_rows:
        if float(r["end"]) > start and float(r["start"]) < end:
            t = str(r.get("text") or "").strip()
            if t:
                hits.append(t)
    text = " ".join(hits)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_chars:
        text = text[:max_chars].rstrip() + "..."
    return text


def target_count(duration: float, candidate_count: int) -> int:
    if duration <= 0:
        return max(4, min(12, candidate_count or 8))
    if duration <= 20:
        base = round(duration / 3.0)
        lo, hi = 4, 8
    elif duration <= 60:
        base = round(duration / 5.0)
        lo, hi = 6, 14
    elif duration <= 180:
        base = round(duration / 7.0)
        lo, hi = 10, 28
    elif duration <= 480:
        base = round(duration / 12.0)
        lo, hi = 18, 40
    else:
        base = round(duration / 25.0)
        lo, hi = 20, 48
    if candidate_count:
        base = round((base + min(candidate_count, hi)) / 2)
    return int(max(lo, min(hi, base)))


def equal_segments(duration: float, count: int) -> List[Dict[str, Any]]:
    if duration <= 0:
        duration = float(count * 5)
    rows = []
    for i in range(count):
        start = duration * i / count
        end = duration * (i + 1) / count
        rows.append({"id": i + 1, "start": round(start, 2), "end": round(end, 2), "duration": round(end - start, 2)})
    return rows


def merge_to_target(segments: List[Dict[str, Any]], target: int) -> List[Dict[str, Any]]:
    if not segments:
        return []
    cleaned: List[Tuple[float, float]] = []
    for seg in segments:
        try:
            start = float(seg.get("start"))
            end = float(seg.get("end"))
        except Exception:
            continue
        if end > start:
            cleaned.append((start, end))
    if not cleaned:
        return []
    cleaned.sort()
    # First merge extremely short neighbors.
    merged: List[List[float]] = []
    for start, end in cleaned:
        if not merged:
            merged.append([start, end])
        elif (end - start) < 1.2:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    if len(merged) <= target:
        return [{"id": i + 1, "start": round(a, 2), "end": round(b, 2), "duration": round(b - a, 2)} for i, (a, b) in enumerate(merged)]
    # Group consecutive segments evenly into target groups.
    out: List[Dict[str, Any]] = []
    n = len(merged)
    for i in range(target):
        a_idx = math.floor(i * n / target)
        b_idx = math.floor((i + 1) * n / target) - 1
        b_idx = max(a_idx, min(n - 1, b_idx))
        start = merged[a_idx][0]
        end = merged[b_idx][1]
        out.append({"id": i + 1, "start": round(start, 2), "end": round(end, 2), "duration": round(end - start, 2)})
    return out


def nearest_frame(frames: List[Dict[str, str]], t: float) -> Dict[str, str]:
    if not frames:
        return {}
    def dist(row: Dict[str, str]) -> float:
        try:
            return abs(float(row.get("timestamp", 0)) - t)
        except Exception:
            return 1e9
    return min(frames, key=dist)


def infer_theme(seed: Dict[str, Any], requested: str, lang: str) -> str:
    req = (requested or "auto").lower()
    if req in THEMES and req != "auto":
        return req
    pref = str(seed.get("preferred_theme") or "auto").lower()
    if pref in THEMES and pref != "auto":
        return pref
    title = str(seed.get("title") or "").lower()
    platform = str(seed.get("source_platform") or "").lower()
    text = title + " " + platform
    if any(k in text for k in ["game", "gaming", "cyber", "night", "concert", "dj"]):
        return "dark"
    if any(k in text for k in ["app", "software", "screen", "tech", "saas", "phone", "ai"]):
        return "tech"
    if any(k in text for k in ["cat", "dog", "pet", "cute", "kitten", "puppy", "猫", "狗", "宠物"]):
        return "cute"
    if any(k in text for k in ["food", "cook", "home", "family", "vlog", "meal", "做饭", "家庭", "生活"]):
        return "warm"
    if any(k in text for k in ["travel", "outdoor", "nature", "mountain", "sea", "citywalk", "旅行", "户外"]):
        return "nature"
    if any(k in text for k in ["luxury", "fashion", "beauty", "jewelry", "watch", "高端", "美妆"]):
        return "luxury"
    return "editorial"


def zh_text(key: str) -> str:
    data = {
        "one_sentence": "基于视频帧、时间轴和可用字幕整理出的自适应参考视频拆解。",
        "core_value": "把原视频转成可复用的分镜、关键帧、脚本和图生视频提示词资产。",
        "decision": "先按自动场景候选建立初稿，再按叙事/动作/信息变化合并成有效分镜；需要人工结合画面进一步精修标题和提示词。",
        "old_problem": "自动切点只代表画面变化，不一定等于可复刻的生产分镜。",
        "asr_none": "未提供可用 ASR / SRT；当前为视觉拆解初稿，请勿把推测内容当作精确台词。",
        "asr_srt": "已读取 SRT 字幕，并按时间范围对齐到分镜。",
        "visual_style": "根据抽帧建立的视觉参考；请结合 contact sheet 进一步补充具体风格。",
        "color_light": "按关键帧观察光线、色彩和场景变化后可继续细化。",
        "camera_language": "以原视频的镜头距离、运动方式、主体位置和画面信息为准。",
        "editing_rhythm": "按事件/动作/信息变化推进，避免机械照搬所有技术切点。",
        "sound_subtitle": "如有原声、旁白、音乐或硬字幕，请在精修时补入。",
        "style_prompt": "参考原视频的真实画面质感、镜头运动、光线环境和字幕节奏，生成一条连续、自然、可复刻的短视频。",
    }
    return data[key]


def en_text(key: str) -> str:
    data = {
        "one_sentence": "An adaptive reference-video breakdown based on frames, timing, and available subtitles.",
        "core_value": "Turn the source video into reusable shots, keyframes, scripts, and image-to-video prompts.",
        "decision": "Start from automatic scene candidates, then merge by narrative, action, and information changes; refine titles and prompts after visual review.",
        "old_problem": "Automatic cuts show visual changes, not necessarily reusable production shots.",
        "asr_none": "No usable ASR/SRT was provided; this is a visual-only draft, so do not treat inferred speech as exact dialogue.",
        "asr_srt": "SRT subtitles were read and aligned to shot time ranges.",
        "visual_style": "Visual reference based on sampled frames; refine after reviewing the contact sheet.",
        "color_light": "Refine lighting and color after observing keyframes and scene changes.",
        "camera_language": "Follow the source video's camera distance, movement, subject placement, and information framing.",
        "editing_rhythm": "Progress by event, action, or information changes instead of copying every technical cut.",
        "sound_subtitle": "Add original sound, voiceover, music, or hard-subtitle notes during refinement when available.",
        "style_prompt": "Use the source video's real visual texture, camera movement, lighting environment, and subtitle rhythm to create a continuous, natural, reproducible short video.",
    }
    return data[key]


def tr(lang: str, key: str) -> str:
    return zh_text(key) if lang.startswith("zh") else en_text(key)


def infer_video_type(seed: Dict[str, Any], theme: str) -> str:
    text = " ".join([
        str(seed.get("title") or ""),
        str(seed.get("source_platform") or ""),
        str(((seed.get("video_profile") or {}).get("aspect") or {}).get("label") or ""),
    ]).lower()
    if any(k in text for k in ["screen", "tutorial", "demo", "saas", "software", "ui", "app"]):
        return "tutorial"
    if any(k in text for k in ["interview", "podcast", "lecture", "course", "talk"]):
        return "talk"
    if any(k in text for k in ["product", "ad", "commercial", "brand", "launch"]):
        return "product"
    if any(k in text for k in ["travel", "trip", "outdoor", "mountain", "sea", "citywalk"]):
        return "travel"
    if any(k in text for k in ["food", "cook", "meal", "kitchen"]):
        return "food"
    if any(k in text for k in ["pet", "cat", "dog", "animal"]) or theme == "cute":
        return "pet"
    if any(k in text for k in ["game", "gaming", "gameplay", "esports"]):
        return "gameplay"
    if any(k in text for k in ["news", "report", "documentary"]):
        return "documentary"
    if any(k in text for k in ["vlog", "daily", "life", "record"]):
        return "vlog"
    return "short-form reference"


def video_type_label(lang: str, kind: str) -> str:
    zh = {
        "tutorial": "教程 / 屏录演示",
        "talk": "访谈 / 讲述型内容",
        "product": "产品展示 / 广告参考",
        "travel": "旅行 / 户外记录",
        "food": "做饭 / 饮食过程",
        "pet": "宠物 / 动物日常",
        "gameplay": "游戏 / 强节奏内容",
        "documentary": "纪实 / 观察型内容",
        "vlog": "日常 vlog / 生活记录",
        "short-form reference": "短视频参考案例",
    }
    en = {
        "tutorial": "tutorial / screen demo",
        "talk": "talk / interview-led content",
        "product": "product showcase / ad reference",
        "travel": "travel / outdoor log",
        "food": "food / cooking process",
        "pet": "pet / animal daily life",
        "gameplay": "gameplay / high-rhythm content",
        "documentary": "documentary / observation-led content",
        "vlog": "daily vlog / lifestyle log",
        "short-form reference": "short-form reference video",
    }
    return zh[kind] if lang.startswith("zh") else en[kind]


def stage_bucket(idx: int, total: int) -> str:
    if idx == 1:
        return "hook"
    if idx == total:
        return "closing"
    pos = idx / max(total, 1)
    if pos <= 0.25:
        return "setup"
    if pos <= 0.55:
        return "advance"
    if pos <= 0.82:
        return "payoff"
    return "transition"


def shot_title(lang: str, idx: int, total: int, start: float, end: float) -> str:
    bucket = stage_bucket(idx, total)
    if lang.startswith("zh"):
        mapping = {
            "hook": "开场钩子与主体亮相",
            "setup": "语境建立与任务抛出",
            "advance": "关键过程推进",
            "payoff": "结果显现与情绪回报",
            "transition": "转场补足与节奏承接",
            "closing": "结尾收束与记忆点",
        }
        return mapping[bucket]
    mapping = {
        "hook": "Opening hook and subject reveal",
        "setup": "Context setup and task framing",
        "advance": "Key process advance",
        "payoff": "Payoff reveal and emotional return",
        "transition": "Transition support and rhythm bridge",
        "closing": "Closing beat and memory point",
    }
    return mapping[bucket]


def suggested_duration(start: float, end: float) -> str:
    d = max(0.5, end - start)
    if d <= 3:
        return "2-3s"
    if d <= 8:
        return "3-5s"
    if d <= 15:
        return "4-6s"
    return "5-8s"


def priority(idx: int, total: int) -> str:
    if idx == 1 or idx == total:
        return "must_keep"
    if total <= 8:
        return "recommended"
    if idx in {2, total - 1}:
        return "recommended"
    return "recommended" if idx % 4 else "optional"


def stage_name(lang: str, order: int, count: int) -> str:
    zh = ["开场/建立", "发展/执行", "推进/变化", "结果/回报", "尾声/收束"]
    en = ["opening/setup", "development/execution", "advance/change", "result/payoff", "ending/closure"]
    bank = zh if lang.startswith("zh") else en
    return bank[order if count == 5 else min(order, 4)]


def build_stages(lang: str, shots: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not shots:
        return []
    count = 3 if len(shots) <= 8 else 4 if len(shots) <= 20 else 5
    out = []
    n = len(shots)
    for i in range(count):
        a = math.floor(i * n / count)
        b = math.floor((i + 1) * n / count) - 1
        b = max(a, min(n - 1, b))
        s0 = float(shots[a]["start"])
        s1 = float(shots[b]["end"])
        first_title = str(shots[a].get("title") or "")
        last_title = str(shots[b].get("title") or "")
        must_keep = sum(1 for shot in shots[a:b + 1] if shot.get("priority") == "must_keep")
        if lang.startswith("zh"):
            name = stage_name(lang, i, count)
            events = f"由分镜 {a + 1:02d}-{b + 1:02d} 组成，从「{first_title}」推进到「{last_title}」，这一段至少包含 {must_keep} 个必须保留的结构点。"
            function = "负责把观众从上一阶段带到下一阶段，优先保留信息变化、任务推进或结果回报，而不是机械保留所有技术切点。"
        else:
            name = stage_name(lang, i, count)
            events = f"Built from shots {a + 1:02d}-{b + 1:02d}, moving from '{first_title}' to '{last_title}', with at least {must_keep} must-keep beats."
            function = "Carries the viewer into the next phase by preserving information change, task progress, or payoff instead of every technical cut."
        out.append({"name": name, "start": round(s0, 2), "end": round(s1, 2), "events": events, "function": function})
    return out


def make_seconds_script(lang: str, shots: List[Dict[str, Any]], target_seconds: int) -> List[Dict[str, str]]:
    if not shots:
        return []
    if target_seconds <= 30:
        keep = [s for s in shots if s.get("priority") != "optional"]
        if len(keep) > 8:
            idxs = sorted(set(round(i * (len(keep) - 1) / 7) for i in range(8)))
            keep = [keep[i] for i in idxs]
    else:
        keep = shots[:]
    unit = max(2.0, target_seconds / max(1, len(keep)))
    rows = []
    cursor = 0.0
    for s in keep:
        start = round(cursor)
        cursor += unit
        end = min(target_seconds, round(cursor))
        if end <= start:
            end = start + 1
        ref = s.get("asset_ref") or f"image {s.get('id')}"
        title = s.get("title") or "shot"
        fn = str(s.get("function_bridge") or "").strip()
        subtitle = str(s.get("subtitle") or "").strip()
        lead = subtitle if subtitle else title
        if lang.startswith("zh"):
            content = f"参考{ref}，用 {title} 承接本段；重点交代「{lead}」".rstrip("。")
            if fn:
                content += f"，并完成 {fn}"
            content += "。"
        else:
            content = f"Use {ref} for {title}; anchor this beat around '{lead}'."
            if fn:
                content += f" Keep the function clear: {fn}"
        rows.append({"time": f"{start}-{end}s", "content": content})
    return rows


def dense_keywords(seed: Dict[str, Any], theme: str, video_type: str) -> List[str]:
    base = [video_type_label("zh", video_type) if re.search(r"[\u4e00-\u9fff]", str(seed.get("title") or "")) else video_type]
    if theme != "editorial":
        base.append(theme)
    profile = seed.get("video_profile") or {}
    if profile.get("scene_density_hint"):
        base.append(str(profile.get("scene_density_hint")))
    if profile.get("has_audio"):
        base.append("with-audio")
    return base


def build_visual_text(lang: str, frame: Dict[str, str], img_ref: str, bucket: str, subtitle: str) -> str:
    frame_path = frame.get("relative_path") or frame.get("path") or img_ref
    if lang.startswith("zh"):
        if subtitle:
            return f"主证据来自 {frame_path}；这一镜建议围绕字幕或口播线索组织主体、景别和动作，不把它当作纯过场。"
        mapping = {
            "hook": f"主证据来自 {frame_path}；这里要先明确主体亮相、场景语境和观看动机。",
            "setup": f"主证据来自 {frame_path}；这一镜要补足空间、人物位置或任务状态，让主线更容易跟上。",
            "advance": f"主证据来自 {frame_path}；这一镜应承载关键动作推进或信息变化，避免只有切换没有内容。",
            "payoff": f"主证据来自 {frame_path}；这里要让结果、情绪回报或关系变化真正落地。",
            "transition": f"主证据来自 {frame_path}；这一镜主要负责转场补足和节奏承接，避免主线断掉。",
            "closing": f"主证据来自 {frame_path}；这里应形成结尾印象或生活尾声，而不是突然掐断。",
        }
        return mapping[bucket]
    if subtitle:
        return f"Primary evidence comes from {frame_path}; organize the shot around the subtitle or spoken cue instead of treating it as filler."
    mapping = {
        "hook": f"Primary evidence comes from {frame_path}; use this beat to reveal the subject, setting, and viewing motive.",
        "setup": f"Primary evidence comes from {frame_path}; use it to clarify space, subject position, or task state.",
        "advance": f"Primary evidence comes from {frame_path}; this shot should carry a real action or information advance.",
        "payoff": f"Primary evidence comes from {frame_path}; land the result, emotional return, or relationship change here.",
        "transition": f"Primary evidence comes from {frame_path}; use it to bridge rhythm and preserve continuity.",
        "closing": f"Primary evidence comes from {frame_path}; end with a memory point instead of an abrupt stop.",
    }
    return mapping[bucket]


def build_action_text(lang: str, bucket: str, subtitle: str) -> str:
    if subtitle:
        if lang.startswith("zh"):
            return f"若保留台词，优先让动作、表情和字幕信息对齐到「{subtitle}」，避免出现画面与信息脱节。"
        return f"If the line is kept, align action, expression, and subtitle timing around '{subtitle}'."
    if lang.startswith("zh"):
        mapping = {
            "hook": "动作重点是把观众迅速拉进场景，并明确谁是主体、为什么值得继续看。",
            "setup": "动作重点是把任务状态、人物关系或空间切换说清楚，让主线真正启动。",
            "advance": "动作重点是推进过程，不要只展示切换本身，要让信息发生变化。",
            "payoff": "动作重点是把结果显现出来，并带出对应的情绪回报或阶段成果。",
            "transition": "动作重点是顺滑过渡，补足必要信息，同时压掉重复动作和空等待。",
            "closing": "动作重点是收尾回看、告别或放松，让视频有余味地结束。",
        }
        return mapping[bucket]
    mapping = {
        "hook": "Pull the viewer in fast and make the subject and motive immediately legible.",
        "setup": "Clarify task state, relationships, or space change so the main line genuinely starts.",
        "advance": "Advance the process itself; the shot should change information, not merely switch angles.",
        "payoff": "Show the result clearly and let the emotional or functional payoff land.",
        "transition": "Bridge smoothly while compressing repeated actions and dead air.",
        "closing": "End on reflection, goodbye, or release so the video has an aftertaste.",
    }
    return mapping[bucket]


def build_bridge_text(lang: str, bucket: str) -> str:
    if lang.startswith("zh"):
        mapping = {
            "hook": "建立观看入口，把观众送入主线。",
            "setup": "把开场语境转成可执行的中段任务。",
            "advance": "持续推进主线，确保这一镜结束时信息状态已经发生变化。",
            "payoff": "把前面的动作积累转成看得见的结果或关系回报。",
            "transition": "补足节奏和连接，保证删减后结构仍然顺。",
            "closing": "完成情绪收束，让结尾像结束而不是断掉。",
        }
        return mapping[bucket]
    mapping = {
        "hook": "Creates the viewing entry point and hands the viewer into the main line.",
        "setup": "Turns the opening context into an executable mid-section task.",
        "advance": "Keeps the main line moving so the information state changes by the end of the shot.",
        "payoff": "Converts earlier setup into a visible result or relationship return.",
        "transition": "Supplies rhythm and connective tissue so compression still reads cleanly.",
        "closing": "Closes emotion and memory so the ending feels intentional, not cut off.",
    }
    return mapping[bucket]


def infer_storyboard_profile(title: str, visual: str, action: str, subtitle: str) -> str:
    text = " ".join([title or "", visual or "", action or "", subtitle or ""]).lower()
    rules = [
        ("cleaner", ["清洁器", "吸尘", "拖地", "集尘", "vacuum", "cleaner", "dust"]),
        ("rafting", ["漂流", "激流", "皮筏", "安全帽", "河道", "raft", "helmet", "river"]),
        ("drive", ["车", "公路", "山路", "车窗", "drive", "road", "window"]),
        ("walk_intro", ["步道", "自我介绍", "vlog", "出门", "walk", "intro"]),
        ("hotel", ["酒店", "房间", "床", "阳台", "hotel", "room", "balcony", "bed"]),
        ("dinner_night", ["晚餐", "菜单", "餐厅", "夜", "dinner", "restaurant", "night"]),
        ("waterside", ["溪边", "玩水", "湿身", "烘干", "树下", "water", "shore", "stream", "dryer"]),
        ("scenic_end", ["花海", "缆车", "落日", "喊泉", "喷泉", "景区", "石桥", "合照", "sunset", "cable", "flower", "bridge"]),
    ]
    for profile, keywords in rules:
        if any(keyword in text for keyword in keywords):
            return profile
    return "generic"


def build_storyboard_fields(lang: str, title: str, visual: str, action: str, subtitle: str, bucket: str, aspect_label: str) -> Dict[str, str]:
    profile = infer_storyboard_profile(title, visual, action, subtitle)
    lens_text = "手机超广角 14-24mm 等效" if "horizontal" in aspect_label or "vertical" in aspect_label else "手机广角镜头"
    zh_presets: Dict[str, Dict[str, str]] = {
        "cleaner": {
            "beat": "中段独立功能插段",
            "intent": "把旅行流水切开，单独交代设备出镜、功能动作和卖点回报。",
            "shot_type": "功能演示镜 / 生活方式插段",
            "shot_size": "近景到特写",
            "camera_angle": "低机位贴地或与设备齐平",
            "camera_movement": "轻推近、平移跟随或固定机位等待动作完成",
            "lens": lens_text,
            "composition": "让设备主体占据画面中心，同时保留猫咪围观或试探动作作为陪体。",
            "lighting": "室内暖光，尽量让机身材质、灰尘毛发和地面反光看清楚。",
            "blocking": "设备完成动作，猫咪在一侧观察、靠近或试探，保证功能信息和生活趣味同时成立。",
            "sound_design": "保留机器运行声、滚刷/吸力感和一句点题字幕，别做成无声产品图。",
            "transition": "作为中段独立模块插入，前后都需要用自拍、遮挡或动作完成来接回主线。",
        },
        "rafting": {
            "beat": "高强度主事件",
            "intent": "给观众明确的危险感、速度感和情绪回报，兑现前面埋下的期待。",
            "shot_type": "主事件动作镜 / 贴脸反应镜",
            "shot_size": "中近景到大近景",
            "camera_angle": "平视贴脸或船头超近距离机位",
            "camera_movement": "跟随船体颠簸前冲，允许抖动和水珠进镜",
            "lens": lens_text,
            "composition": "主体脸部和安全帽占前景，河道、两岸山体和其他船只保留在后景形成速度参考。",
            "lighting": "户外自然光，高饱和水面反光和橙色救生衣要保留。",
            "blocking": "主角猫正对镜头给反应，同伴分布在船头和两侧，把整船人的紧张感带出来。",
            "sound_design": "保留水流、尖叫、船体拍水和简短字幕提问，声音要比画面更有冲击。",
            "transition": "可用硬切或动作匹配直接进入激流，结束时再切上岸或喘口气的余波镜头。",
        },
        "drive": {
            "beat": "出发路程推进",
            "intent": "把地点切换和旅程长度交代清楚，让观众知道正在往目的地移动。",
            "shot_type": "路程推进镜 / 车内陪伴镜",
            "shot_size": "中景到中近景",
            "camera_angle": "车窗平视、车内侧拍或副驾视角",
            "camera_movement": "随车辆自然移动，允许背景横向掠过形成位移感",
            "lens": lens_text,
            "composition": "主体靠窗或坐在前景，山路、公路护栏和远景山体留在中后景。",
            "lighting": "白天自然光为主，车内外亮度反差不要压得太平。",
            "blocking": "猫咪看窗外、探头、吃零食或发呆，让路程不只是空风景。",
            "sound_design": "路噪、车速感和一句简单口播比配乐更重要。",
            "transition": "作为空间位移段，后面通常接到店、下车或目的地确认镜头。",
        },
        "walk_intro": {
            "beat": "正片入口与人物亮相",
            "intent": "用口播或硬字幕交代这是一次什么出游，让主角身份成立。",
            "shot_type": "自我介绍镜 / 跟行建立镜",
            "shot_size": "贴脸近景到低机位中景",
            "camera_angle": "平视自拍或低机位跟拍",
            "camera_movement": "轻手持前移、后退或跟走",
            "lens": lens_text,
            "composition": "主角猫居中或略偏前景，步道、绿植和城市背景作为空间说明。",
            "lighting": "通透白天自然光，保留 vlog 的日常清爽感。",
            "blocking": "主角对镜说话或朝镜头走来，同伴和行人做次级运动背景。",
            "sound_design": "保留一句口播或硬字幕，别只剩纯配乐空镜。",
            "transition": "从开场钩子切回这里时要立刻把节奏稳住，随后进入出门上路。",
        },
        "hotel": {
            "beat": "到店确认与落地缓冲",
            "intent": "把旅程从在路上转成已经抵达，让观众获得生活落地感。",
            "shot_type": "到店确认镜 / 室内建立镜",
            "shot_size": "中景到大全景",
            "camera_angle": "平视室内机位或阳台外看",
            "camera_movement": "轻推入、固定观察或缓慢横移",
            "lens": lens_text,
            "composition": "保留房间纵深、床位、门口和阳台景，把住处条件一次讲清楚。",
            "lighting": "暖色室内灯或傍晚蓝调窗外景并置。",
            "blocking": "猫咪进房、瘫床、看景或回头确认镜头，让到店状态可感知。",
            "sound_design": "环境声要留一点，不要让酒店段完全失去生活质感。",
            "transition": "这一段通常承上接路程、下接晚餐或夜间插段。",
        },
        "dinner_night": {
            "beat": "第一晚生活感段落",
            "intent": "补足吃饭和夜景体验，让 vlog 不只是赶路和景点打卡。",
            "shot_type": "用餐展示镜 / 夜景生活镜",
            "shot_size": "中景到近景",
            "camera_angle": "桌面对拍、平视对坐或夜景贴脸自拍",
            "camera_movement": "固定机位为主，靠人物动作和夜景人流形成变化",
            "lens": lens_text,
            "composition": "桌面菜品或夜间人流要占据第二层信息，不能只剩猫脸特写。",
            "lighting": "暖黄室内光或蓝黑夜景背景，保留冷热对比。",
            "blocking": "猫咪夹菜、看菜单、走夜路或看镜头吐槽，动作偏生活化。",
            "sound_design": "餐厅环境音、夜间脚步和一句吐槽字幕即可撑起氛围。",
            "transition": "为回房或中段插模块做情绪放缓，别剪得像第二次开场。",
        },
        "waterside": {
            "beat": "主事件后的放松回落",
            "intent": "把漂流后的狼狈、恢复和玩水状态交代出来，节奏从高强度转松弛。",
            "shot_type": "恢复段 / 景区生活镜",
            "shot_size": "中景到近景",
            "camera_angle": "平视或略低机位贴近水面",
            "camera_movement": "轻跟随、轻推近，动作幅度明显小于漂流段",
            "lens": lens_text,
            "composition": "让溪水、石头、树荫或岸边游客构成背景，强调主事件后的余波环境。",
            "lighting": "正午到下午自然光，亮而不躁，水面反光要保留通透感。",
            "blocking": "猫咪甩水、发呆、玩水或在树下瘫着恢复，把松弛感立住。",
            "sound_design": "水声、游客环境声和轻松吐槽字幕都比大音乐更适合这段。",
            "transition": "这里负责把节奏从漂流主事件拉平，再送去景区打卡和收尾段。",
        },
        "scenic_end": {
            "beat": "景区打卡与收尾抬情绪",
            "intent": "把景点玩法、花海和落日余味收拢成一次完整旅行的结束句。",
            "shot_type": "景区展示镜 / 收尾合照镜",
            "shot_size": "中景到大全景",
            "camera_angle": "平视合照、缆车视角或远景看山谷",
            "camera_movement": "缓慢平移、前移或借缆车自然前进完成镜头运动",
            "lens": lens_text,
            "composition": "主体猫群与游客/花海/缆车同框，前景有人物，后景有地标，层次不能空。",
            "lighting": "下午到日落暖光，允许逆光和轮廓光带出旅行尾声。",
            "blocking": "猫咪看景、互动打卡或朝镜头合照，群像关系比单只特写更重要。",
            "sound_design": "景区环境声、游客杂音和一句告别字幕就够，不要过度煽情配乐。",
            "transition": "进入这里后就不要再回到中段功能信息，应该一路走向结束。",
        },
        "generic": {
            "beat": "结构推进镜",
            "intent": "让信息状态在这一段内发生可见变化，而不是只做技术切换。",
            "shot_type": "叙事推进镜",
            "shot_size": "中景到近景",
            "camera_angle": "平视为主",
            "camera_movement": "轻手持跟随或固定观察",
            "lens": lens_text,
            "composition": "主体占前景，环境提供第二层信息。",
            "lighting": "沿用现场自然光和实景光线。",
            "blocking": "让主体动作和环境变化在同一镜内成立。",
            "sound_design": "保留现场声或一句点题字幕。",
            "transition": "通过动作、视线或空间切换把下一镜送进来。",
        },
    }
    zh_overrides: Dict[str, Dict[str, str]] = {
        "cleaner": {
            "visual": "围绕房间地面、清洁器机身、毛发痕迹和围观猫咪组织画面，让观众一眼看出这是旅行房间里的真实使用片段。",
            "action_emotion": "核心动作是设备启动、贴地移动和猫咪围观试探，情绪偏轻松好奇，不要拍成纯口播硬广。",
            "function_bridge": "把旅行主线暂时切开，单独兑现清洁器的工作过程和结果回报，再顺滑接回旅途。",
            "negative_prompt": "避免白底电商棚拍、忽略地面使用痕迹、忽略猫咪与设备的真实互动。",
            "generation_notes": "优先保留房间语境和设备实际工作状态，不要把插段拍成独立广告素材。",
        },
        "rafting": {
            "visual": "重点交代安全帽、漂流船、河道和主体贴脸反应，让观众马上识别出这是激流水上项目。",
            "action_emotion": "动作以冲坡、颠簸、溅水和表情回报为主，情绪要有惊险和兴奋，不要磨平成平稳风景浏览。",
            "function_bridge": "承担主事件的预热、兑现或余波回报，让漂流成为整条 vlog 真正的记忆点。",
            "negative_prompt": "避免稳定得像三脚架宣传片、缺少激流水道、缺少贴脸反应或安全装备信息。",
            "generation_notes": "允许真实抖动、水珠遮挡和现场噪声，重点是把项目体验感打出来。",
        },
        "drive": {
            "visual": "把车窗、公路护栏、远山和车内猫咪的关系讲清楚，让观众明确看到这是在赶路。",
            "action_emotion": "动作以看窗外、探头、随车移动为主，情绪是轻松上路，不要剪成纯风光 montage。",
            "function_bridge": "承担空间位移，把出发状态推进到目的地或下一个明确落点。",
            "negative_prompt": "避免只剩空风景、缺少车内主体、把公路环境替换成完全不相关场景。",
            "generation_notes": "优先保留车内外的连续关系，让人读得出“正在去哪里”的过程感。",
        },
        "walk_intro": {
            "visual": "围绕步道、自我介绍、背包和出门动作建立正片入口，让主体身份和今天要玩的事情同时成立。",
            "action_emotion": "动作是面对镜头说明、向前走和准备出发，情绪偏轻松日常，是把冷开场拉回 vlog 正片的关键缓冲。",
            "function_bridge": "把吸睛钩子转成可追随的旅行主线，告诉观众现在正式开始记录这次出游。",
            "negative_prompt": "避免只剩空步道或无语义跟拍，避免把主体拍成毫无任务感的随机路人镜头。",
            "generation_notes": "这类镜头的价值在于交代“谁在拍、要去哪里”，不要只保留形式上的走路动作。",
        },
        "hotel": {
            "visual": "重点交代房间、床铺、窗景或阳台，让观众确认已经到店并进入住宿状态。",
            "action_emotion": "动作以进房、瘫床、看窗景、自拍汇报为主，情绪从赶路切到放松安顿。",
            "function_bridge": "把路上过程落到具体住处，为晚餐、夜段和房间插段提供生活落点。",
            "negative_prompt": "避免拍成无地点信息的抽象室内，避免丢掉床铺、窗景或房间陈设等到店证据。",
            "generation_notes": "优先让空间可识别，而不是只拍主体脸部特写。",
        },
        "dinner_night": {
            "visual": "把菜单、餐桌、夜间街景和主体状态串起来，体现第一晚吃饭和夜游的生活感。",
            "action_emotion": "动作以看菜单、吃饭、夜走和轻松吐槽为主，情绪偏放松，不需要高强度戏剧化处理。",
            "function_bridge": "补足旅行生活层，让片子不只是赶路和景点，还包含真正可感知的一晚。",
            "negative_prompt": "避免只剩食物特写或纯夜景空镜，避免把晚餐段拍成脱离 vlog 的美食广告。",
            "generation_notes": "这类段落的重点是生活气息和节奏放缓，不是炫技转场。",
        },
        "waterside": {
            "visual": "交代溪水、岸边石头、湿身状态或树下休息等恢复场景，让观众看懂主事件之后的放松余波。",
            "action_emotion": "动作以玩水、整理毛发、发呆和恢复为主，情绪明显比漂流段平和。",
            "function_bridge": "负责把高潮后的余波和恢复过程讲清楚，再把节奏送入更松弛的景区漫游。",
            "negative_prompt": "避免继续沿用高强度动作镜语言，避免抹掉水边和恢复状态的环境证据。",
            "generation_notes": "优先保留恢复和放松的层次，让节奏回落真实可感。",
        },
        "scenic_end": {
            "visual": "围绕石桥、喊泉、缆车、花海、落日和合照这些地标信息组织画面，让结尾有明确的景区记忆点。",
            "action_emotion": "动作以打卡、看景、合照和告别为主，情绪从满足过渡到留念，不需要再引入新的冲突。",
            "function_bridge": "把后半程景区漫游、上山和日落收尾串成一个逐步抬升的结束句。",
            "negative_prompt": "避免只剩无人物风景，避免引入新的项目信息打断收尾，避免把结尾切得像突然中断。",
            "generation_notes": "优先让地标景观和主体群像同时成立，保证最后的旅行收束感。",
        },
        "generic": {
            "visual": "根据关键帧把主体、场景和正在发生的状态讲清楚，避免只写抽象结构标签。",
            "action_emotion": "让动作变化和情绪状态可感知，不要把镜头描述停留在“起承转合”层面。",
            "function_bridge": "说明这一镜为什么存在，以及它如何把前后镜头连接起来。",
            "negative_prompt": "避免空泛模板词、无主体的环境描述和与原视频无关的风格漂移。",
            "generation_notes": "先把视频里真实可见的信息写清楚，再谈结构功能，不要反过来。",
        },
    }
    if lang.startswith("zh"):
        picked = zh_presets.get(profile, zh_presets["generic"])
        return {**picked, **zh_overrides.get(profile, zh_overrides["generic"])}
    return {
        "beat": "story beat",
        "intent": "Advance the sequence with grounded visual information instead of placeholder copy.",
        "shot_type": "narrative shot",
        "shot_size": "medium to close",
        "camera_angle": "eye-level or low companion angle",
        "camera_movement": "light handheld follow or fixed observational camera",
        "lens": "phone wide angle",
        "composition": "Keep subject in the foreground and use the setting as a readable second layer.",
        "lighting": "Preserve practical light and the source scene's real color temperature.",
        "blocking": "Use subject motion and environmental change to make the beat legible.",
        "sound_design": "Keep practical sound and one clear subtitle or spoken cue when available.",
        "transition": "Connect through action, space, or gaze so the next beat arrives naturally.",
    }


def build_rebuild_judgment(lang: str, candidate_count: int, shot_count: int, has_srt: bool, theme: str, density_hint: str) -> Dict[str, Any]:
    if lang.startswith("zh"):
        decision = f"本次先吸收 {candidate_count} 个自动候选段，再收敛成 {shot_count} 个有效分镜；拆解目标不是保留所有切点，而是保留真正承担叙事、动作推进和结果回报的段落。"
        old_problem = f"自动切点更偏向视觉变化，当前素材{'含有可对齐字幕' if has_srt else '缺少可用字幕轨'}，且整体属于 {theme} / {density_hint} 观看节奏，因此需要把重复动作并段，把结果段和收束段单独抬高。"
    else:
        decision = f"The draft starts from {candidate_count} automatic candidates, then contracts them into {shot_count} effective beats focused on narrative, action, and payoff instead of every cut."
        old_problem = f"Automatic cuts overfit visual change. This material {'has aligned subtitle evidence' if has_srt else 'does not have usable subtitle evidence'}, and the overall rhythm is {theme} / {density_hint}, so repeated motion should be merged while payoff and closure beats should be elevated."
    return {"decision": decision, "old_problem": old_problem, "tags": [theme, density_hint]}


def build_style_layer(lang: str, seed: Dict[str, Any], theme: str, has_srt: bool) -> Dict[str, str]:
    profile = seed.get("video_profile") or {}
    aspect = ((profile.get("aspect") or {}).get("label")) or "unknown aspect"
    density = str(profile.get("scene_density_hint") or "moderate-cut")
    has_audio = bool(profile.get("has_audio"))
    duration = float(seed.get("duration") or 0.0)
    cut_count = int(profile.get("scene_cut_count") or 0)
    cuts_per_min = float(profile.get("scene_cuts_per_minute") or 0.0)
    if lang.startswith("zh"):
        return {
            "overall_video_style": f"从当前视频样本看，这是一条 {aspect}、时长约 {duration:.1f}s、候选切点约 {cut_count} 个（约 {cuts_per_min:.1f} cuts/min）的 {theme} 向参考视频。整体更偏真实记录感和连续信息推进，而不是长镜头抒情片或强广告包装；拆解时应把重点放在动作推进、空间切换、结果呈现和节奏起伏上。",
            "visual_style": f"整体建议按 {theme} 方向理解，但保留真实记录感；画幅为 {aspect}，优先把主体和环境关系说清楚，不做过度广告化处理。",
            "color_light": f"按关键帧延续现场光线和可见色温，避免为了‘高级感’强行统一色调；{density} 节奏下更需要让光线变化服务信息推进。",
            "camera_language": f"镜头语言以原视频已有的景别、主体朝向和运动趋势为准；在 {aspect} 画幅里优先保留主体辨识度和运动方向。",
            "editing_rhythm": f"当前素材属于 {density} 节奏，应按段落功能做删并：重复切点压缩，关键推进和结果段放大，收尾段保留余味。",
            "sound_subtitle": "已读取字幕，可把字幕当作强证据对齐动作和信息。" if has_srt else ("有原视频音轨但未形成可用字幕，当前更多依赖视觉证据判断节奏。" if has_audio else "缺少音轨或可用字幕时，重点依赖画面动作、视线和空间变化判断节奏。"),
            "reusable_prompt_block": f"保持 {theme} 气质下的真实记录感，沿用原片的主体构图、镜头运动、现场光线和节奏承接；不要额外制造广告腔、过度景深或无根据的电影化包装。",
        }
    return {
        "overall_video_style": f"This sample reads as a {theme}-leaning reference clip in {aspect}, about {duration:.1f}s long with roughly {cut_count} candidate cuts ({cuts_per_min:.1f} cuts/min). It behaves more like a real captured short-form piece driven by information and action flow than a slow lyrical sequence or a heavily polished ad.",
        "visual_style": f"Read the case through a {theme} lens while preserving documentary texture. The source uses {aspect}, so keep subject-environment relationships legible instead of over-polishing it.",
        "color_light": f"Carry forward visible practical light and color temperature. In a {density} rhythm, lighting changes should support information flow rather than beautification alone.",
        "camera_language": f"Follow the source framing distance, subject orientation, and movement trend. In the {aspect} frame, preserve subject readability and movement direction first.",
        "editing_rhythm": f"This material behaves like a {density} cut pattern: compress repeated cuts, enlarge true advances and payoff beats, and leave closure with a little aftertaste.",
        "sound_subtitle": "Subtitles were aligned and can serve as hard evidence for timing and information." if has_srt else ("The source has audio but no usable subtitle track, so rhythm decisions lean more on visual evidence." if has_audio else "Without audio or usable subtitles, rhythm must be judged from motion, gaze, and spatial change."),
        "reusable_prompt_block": f"Preserve the source's documentary texture within a {theme} mood. Keep framing, movement, practical light, and beat-to-beat continuity; avoid generic ad polish or ungrounded cinematic flourishes.",
    }


def build_production_strategy(lang: str, shots: List[Dict[str, Any]], video_type: str) -> Dict[str, Any]:
    must_keep_titles = [str(s.get("title") or "") for s in shots if s.get("priority") == "must_keep"][:3]
    optional_count = sum(1 for s in shots if s.get("priority") == "optional")
    if lang.startswith("zh"):
        return {
            "remake_angle": f"把这条 {video_type_label(lang, video_type)} 拆成可复刻的短视频脚本，而不是逐镜头临摹。",
            "must_preserve": must_keep_titles or ["开场钩子", "关键推进", "结果回报"],
            "can_compress": [f"可优先压缩 {optional_count} 个 optional 段落", "重复动作", "纯技术切换", "无新增信息的等待时间"],
            "risks": ["如果直接沿用自动草稿，报告会更像字段堆叠而不是结构判断。", "若缺少字幕证据，台词和情绪只能保守描述。"],
        }
    return {
        "remake_angle": f"Turn this {video_type_label(lang, video_type)} into a reproducible short-form script instead of copying every shot literally.",
        "must_preserve": must_keep_titles or ["opening hook", "key advance", "payoff"],
        "can_compress": [f"Start by compressing the {optional_count} optional beats", "repeated motion", "technical-only cuts", "waiting time with no new information"],
        "risks": ["If the automatic draft is rendered directly, the report reads like field output instead of decomposition judgment.", "Without subtitle evidence, dialogue and emotion should stay conservative."],
    }


def build_structure_outline(lang: str, shots: List[Dict[str, Any]]) -> List[str]:
    if not shots:
        return []
    if lang.startswith("zh"):
        return [
            "开头先用最抓眼的一镜做观看入口，不要一上来就平铺直叙说明背景。",
            "随后尽快交代人物、地点和此行要做什么，让观众知道这不是散镜头拼接，而是一条可追的主线。",
            "中段把真正承担推进作用的动作、空间切换和任务执行保留下来，重复镜头只做压缩，不要机械照搬所有切点。",
            "如果视频里存在独立的小模块或插段，要把它当作结构节点处理，而不是当作可以随意删除的边角料。",
            "结果段要看到主事件真正发生，既有过程强度，也有到达/完成后的回报感。",
            "结尾保留余味或生活尾声，让视频像一次完整经历收住，而不是突然掐断。",
        ]
    return [
        "Open with the most eye-catching beat instead of flat exposition.",
        "Clarify subject, place, and mission early so the viewer can follow a real main line.",
        "Preserve action, spatial change, and task progress; compress repeated cuts instead of copying them all.",
        "Treat any side module or inserted sequence as a structural node rather than disposable filler.",
        "Let the main event visibly happen so payoff feels earned, not implied.",
        "End with closure or aftertaste so the video finishes like an experience, not a cutoff.",
    ]


def pick_compressed_shot_ids(shots: List[Dict[str, Any]]) -> List[int]:
    if not shots:
        return []
    total = len(shots)
    picked: List[int] = []
    seen: set[int] = set()

    def add(idx: int) -> None:
        idx = max(1, min(total, idx))
        if idx not in seen:
            picked.append(idx)
            seen.add(idx)

    add(1)
    bucket_pick: Dict[str, int] = {}
    for idx, shot in enumerate(shots, 1):
        bucket = stage_bucket(idx, total)
        current = bucket_pick.get(bucket)
        if current is None:
            bucket_pick[bucket] = idx
            continue
        current_shot = shots[current - 1]
        if shot.get("priority") == "must_keep" and current_shot.get("priority") != "must_keep":
            bucket_pick[bucket] = idx
    for bucket in ["setup", "advance", "payoff", "transition"]:
        if bucket in bucket_pick:
            add(bucket_pick[bucket])
    add(total)

    if len(picked) > 6:
        must_keep = [idx for idx in picked if shots[idx - 1].get("priority") == "must_keep"]
        others = [idx for idx in picked if idx not in must_keep]
        picked = must_keep[:]
        while len(picked) < 6 and others:
            picked.append(others.pop(0))
    while len(picked) < min(6, total):
        for idx in range(1, total + 1):
            if idx not in seen:
                add(idx)
            if len(picked) >= min(6, total):
                break
    return sorted(picked[:6])


def spread_plan_ids(shots: List[Dict[str, Any]], cap: int) -> List[int]:
    if not shots:
        return []
    total = len(shots)
    if total <= cap:
        return list(range(1, total + 1))
    picked = sorted(set(round(i * (total - 1) / max(1, cap - 1)) + 1 for i in range(cap)))
    if 1 not in picked:
        picked.insert(0, 1)
    if total not in picked:
        picked.append(total)
    return sorted(picked[:cap])


def build_frame_plan(shots: List[Dict[str, Any]], ids: List[int]) -> List[Dict[str, Any]]:
    plan: List[Dict[str, Any]] = []
    for idx in ids:
        if idx < 1 or idx > len(shots):
            continue
        shot = shots[idx - 1]
        plan.append({
            "asset_ref": shot.get("asset_ref") or f"image {idx}",
            "shot_ids": [idx],
            "label": shot.get("title") or f"shot {idx}",
            "time": f"{shot.get('start', '')}-{shot.get('end', '')}s",
        })
    return plan


def build_prompt_text(lang: str, story_chain: List[str], plan: List[Dict[str, Any]], compact: bool) -> str:
    if not plan:
        return ""
    if lang.startswith("zh"):
        lines = [f"@{item.get('asset_ref')} = {item.get('label')}（{item.get('time')}）" for item in plan]
        order_text = " → ".join(str(item.get("label") or "") for item in plan)
        body = (
            "请严格按以上图片顺序生成一条连续短视频。整体保持原片的主体身份、场景承接、镜头运动、光线变化和字幕/声音节奏，"
            "不要改成广告片、MV 式空镜拼接或与原片无关的电影化包装。"
        )
        if compact:
            body += " 这是压缩版，只保留开场钩子、语境建立、关键推进、结果回报和结尾收束；可以压掉重复动作，但不能压掉结构跳板。"
        else:
            body += " 这是全片串联版，虽然可以合并重复动作，但必须保留主线启动、中段推进、结果落地和结尾余味。"
        body += f" 叙事顺序依次完成：{order_text}。"
        if story_chain:
            body += f" 结构主线参考：{' → '.join(story_chain)}。"
        intro = "功能帧顺序：" if compact else "关键帧顺序："
        return intro + "\n" + "\n".join(lines) + "\n\n" + body
    lines = [f"@{item.get('asset_ref')} = {item.get('label')} ({item.get('time')})" for item in plan]
    order_text = " -> ".join(str(item.get("label") or "") for item in plan)
    body = (
        "Generate one continuous short video in the exact order above. Preserve subject identity, setting continuity, camera logic, lighting progression, and subtitle/sound rhythm from the source. "
        "Do not turn it into an unrelated ad, mood reel, or generic cinematic montage."
    )
    if compact:
        body += " This is the compressed version, so keep the hook, setup, main advance, payoff, and closure while removing repeated motion only."
    else:
        body += " This is the full linked version, so repeated moments may be merged, but the main line, mid-section progress, payoff, and ending aftertaste must stay intact."
    body += f" Narrative order: {order_text}."
    if story_chain:
        body += " Structural line: " + " -> ".join(story_chain) + "."
    intro = "Functional-frame order:" if compact else "Keyframe order:"
    return intro + "\n" + "\n".join(lines) + "\n\n" + body


def main() -> int:
    ap = argparse.ArgumentParser(description="create adaptive starter analysis for prepared video project")
    ap.add_argument("--project", required=True)
    ap.add_argument("--out", default="")
    ap.add_argument("--language", default="auto")
    ap.add_argument("--theme", default="auto")
    ap.add_argument("--target-shots", type=int, default=0)
    args = ap.parse_args()

    project = Path(args.project).expanduser().resolve()
    seed = load_json(find_project_file(project, "case_seed.json"), {}) or {}
    lang = choose_language(seed, args.language)
    theme = infer_theme(seed, args.theme, lang)
    duration = float(seed.get("duration") or 0.0)
    draft_segments = load_json(find_project_file(project, "01-analysis", "segments-draft.json"), []) or []
    frames = read_csv(find_project_file(project, "01-analysis", "frame-index.csv"))
    srt_path = find_first_srt(project, seed)
    srt_rows = parse_srt(srt_path) if srt_path else []
    video_type = infer_video_type(seed, theme)
    density_hint = str(((seed.get("video_profile") or {}).get("scene_density_hint")) or "moderate-cut")

    target = args.target_shots or target_count(duration, len(draft_segments))
    segments = merge_to_target(draft_segments, target)
    if not segments:
        segments = equal_segments(duration, target)
    total = len(segments)
    aspect_label = str((((seed.get("video_profile") or {}).get("aspect") or {}).get("label")) or "")

    shots: List[Dict[str, Any]] = []
    assets: List[Dict[str, Any]] = []
    for i, seg in enumerate(segments, 1):
        start = float(seg["start"])
        end = float(seg["end"])
        mid = start + (end - start) / 2
        frame = nearest_frame(frames, mid)
        img_ref = f"image {i}"
        subtitle = overlap_text(srt_rows, start, end)
        bucket = stage_bucket(i, total)
        if lang.startswith("zh"):
            visual = build_visual_text(lang, frame, img_ref, bucket, subtitle)
            action = build_action_text(lang, bucket, subtitle)
            bridge = build_bridge_text(lang, bucket)
            prompt = f"参考{img_ref}，按原视频真实风格生成这一镜：保持主体、场景、光线和镜头运动一致，呈现 {start:.2f}-{end:.2f}s 的动作/信息变化，不要过度电影化。"
        else:
            visual = build_visual_text(lang, frame, img_ref, bucket, subtitle)
            action = build_action_text(lang, bucket, subtitle)
            bridge = build_bridge_text(lang, bucket)
            prompt = f"Use {img_ref} as reference and generate this shot in the source video's real style: keep subject, setting, lighting, and camera movement consistent while showing the {start:.2f}-{end:.2f}s action/information change; avoid over-cinematic polish."
        title = shot_title(lang, i, total, start, end)
        storyboard_fields = build_storyboard_fields(lang, title, visual, action, subtitle, bucket, aspect_label)
        shot = {
            "id": i,
            "title": title,
            "start": round(start, 2),
            "end": round(end, 2),
            "suggested_duration": suggested_duration(start, end),
            "priority": priority(i, total),
            "subtitle": subtitle,
            "visual": storyboard_fields.get("visual", visual),
            "action_emotion": storyboard_fields.get("action_emotion", action),
            "function_bridge": storyboard_fields.get("function_bridge", bridge),
            "asset_ref": img_ref,
            "beat": storyboard_fields.get("beat", ""),
            "intent": storyboard_fields.get("intent", ""),
            "shot_type": storyboard_fields.get("shot_type", ""),
            "shot_size": storyboard_fields.get("shot_size", ""),
            "camera_angle": storyboard_fields.get("camera_angle", ""),
            "camera_movement": storyboard_fields.get("camera_movement", ""),
            "lens": storyboard_fields.get("lens", ""),
            "composition": storyboard_fields.get("composition", ""),
            "lighting": storyboard_fields.get("lighting", ""),
            "blocking": storyboard_fields.get("blocking", ""),
            "sound_design": storyboard_fields.get("sound_design", ""),
            "transition": storyboard_fields.get("transition", ""),
            "scene": stage_name(lang, max(0, min(4, round((i - 1) * 4 / max(total - 1, 1)))), 5),
            "subject": video_type_label(lang, video_type),
            "evidence": f"{frame.get('relative_path') or frame.get('path') or img_ref}; source {start:.2f}-{end:.2f}s" + (f"; subtitle: {subtitle}" if subtitle else ""),
            "negative_prompt": storyboard_fields.get("negative_prompt", "avoid style drift, random extra subjects, mismatched setting, over-polished look"),
            "generation_notes": storyboard_fields.get("generation_notes", "automatic draft; refine after watching shot clip and keyframe"),
            "remake_notes": "",
            "status": "To do",
            "owner": "",
            "reviewer_notes": "",
            "single_shot_prompt": prompt,
        }
        shots.append(shot)
        if frame:
            assets.append({
                "id": i,
                "title": shot["title"],
                "path": frame.get("relative_path") or frame.get("path") or "",
                "shot_id": i,
                "role": shot["visual"],
            })

    if lang.startswith("zh"):
        content_profile = {
            "content_type": video_type_label(lang, video_type),
            "story_mode": "自适应：按观看入口、过程推进、结果回报和收束记忆点组织",
            "production_goal": "参考视频拆解、分镜复刻、AI 视频提示词生产",
            "target_platform": seed.get("source_platform") or "unknown",
            "mood_keywords": dense_keywords(seed, theme, video_type),
            "audience_takeaway": "优先看清主线如何启动、推进、回报和收束，再决定哪些镜头必须保留。",
        }
        story_chain = ["开场钩子与主体亮相", "语境建立与任务抛出", "关键过程推进", "结果回报与收束"]
        full_prompt = "按上传图片顺序参考所有关键帧，生成一条与原视频结构一致的短视频：保留每张图对应的主体、场景、动作承接和字幕/声音节奏；整体风格以原视频为准，不要套用无关模板。"
        compact_prompt = "从全部关键帧中优先保留开场、关键推进、结果/回报和结尾收束，压缩生成一条 6 图以内的连续短视频。"
    else:
        content_profile = {
            "content_type": video_type_label(lang, video_type),
            "story_mode": "adaptive: organized by hook, setup, process advance, payoff, and closure",
            "production_goal": "reference-video breakdown, shot remake, ai-video prompt production",
            "target_platform": seed.get("source_platform") or "unknown",
            "mood_keywords": dense_keywords(seed, theme, video_type),
            "audience_takeaway": "Understand how the main line opens, advances, pays off, and closes before preserving individual cuts.",
        }
        story_chain = ["opening hook and subject reveal", "context setup and task framing", "key process advance", "payoff and closure"]
        full_prompt = "Use all uploaded keyframes in order to generate a short video matching the source video's structure: preserve each image's subject, setting, action continuity, and subtitle/sound rhythm; follow the source style instead of applying an unrelated template."
        compact_prompt = "Select the opening, key advance, payoff/result, and closing frames, then compress them into a coherent video using no more than six functional images."

    full_frame_plan = build_frame_plan(shots, spread_plan_ids(shots, 10))
    compressed_ids = pick_compressed_shot_ids(shots)
    compressed_frame_plan = build_frame_plan(shots, compressed_ids)
    full_prompt = build_prompt_text(lang, story_chain, full_frame_plan, compact=False)
    compact_prompt = build_prompt_text(lang, story_chain, compressed_frame_plan, compact=True)

    rebuild = build_rebuild_judgment(lang, len(draft_segments), len(segments), bool(srt_rows), theme, density_hint)
    style_layer = build_style_layer(lang, seed, theme, bool(srt_rows))
    production_strategy = build_production_strategy(lang, shots, video_type)

    analysis = {
        "case": {
            "title": seed.get("title") or "video reference case",
            "source_platform": seed.get("source_platform") or "unknown",
            "video_type": video_type_label(lang, video_type),
            "original_duration": round(duration, 2),
            "effective_shot_count": len(shots),
            "asr_status": tr(lang, "asr_srt") if srt_rows else tr(lang, "asr_none"),
            "outputs": ["html", "1-3 markdown files", "standard Excel storyboard", "shot clips", "prompt pack", "keyframe assets"],
            "one_sentence": tr(lang, "one_sentence"),
            "core_reusable_value": tr(lang, "core_value"),
        },
        "content_profile": content_profile,
        "report_theme": {"name": theme, "rationale": "auto-inferred from title/platform; refine after visual review"},
        "rebuild_judgment": rebuild,
        "structure_title": "内容推进闭环" if lang.startswith("zh") else "story progression loop",
        "structure_outline": build_structure_outline(lang, shots),
        "story_chain": story_chain,
        "stages": build_stages(lang, shots),
        "style_layer": style_layer,
        "production_strategy": production_strategy,
        "asr_summary": {
            "note": tr(lang, "asr_srt") if srt_rows else tr(lang, "asr_none"),
            "rows": [
                {"id": f"{s['id']:02d}", "time": f"{fmt(s['start'])}-{fmt(s['end'])}s", "text": s.get("subtitle", ""), "visual_cue": s.get("title", "")}
                for s in shots if s.get("subtitle")
            ],
        },
        "shots": shots,
        "assets": assets,
        "seconds_scripts": {
            "complete_45_55": make_seconds_script(lang, shots, 55),
            "compressed_24_30": make_seconds_script(lang, shots, 30),
        },
        "full_frame_plan": full_frame_plan,
        "compressed_frame_ids": compressed_ids,
        "compressed_frame_plan": compressed_frame_plan,
        "full_submission_prompt": full_prompt,
        "compressed_6_frame_prompt": compact_prompt,
        "custom_sections": [
            {"title": "Draft status" if not lang.startswith("zh") else "初稿状态", "body": "This draft is renderable for any video, but it should still be refined with concrete visual observations before final delivery." if not lang.startswith("zh") else "这是一份可直接渲染的通用初稿，但正式交付前仍应结合关键帧、字幕和语义判断继续精修。"},
            {"title": "Dense summary" if not lang.startswith("zh") else "高密度摘要", "body": (
                f"本次从 {len(draft_segments)} 个自动候选段收敛为 {len(shots)} 个有效分镜，结构主线为："
                + " → ".join(story_chain)
                if lang.startswith('zh') else
                f"This pass contracts {len(draft_segments)} automatic candidates into {len(shots)} effective beats, following the line: "
                + " -> ".join(story_chain)
            )},
        ],
        "path_notes": [
            {"label": "project", "path": project.as_posix()},
            {"label": "source video", "path": seed.get("source_video_project") or seed.get("source_video_original") or ""},
            {"label": "contact sheet", "path": seed.get("frame_contact_sheet") or ""},
            {"label": "frame index", "path": seed.get("frame_index") or "analysis/csv/frame-index.csv"},
            {"label": "scene candidates", "path": seed.get("scene_cuts") or "analysis/csv/scene-cuts.csv"},
        ],
    }

    out = Path(args.out).expanduser().resolve() if args.out else project / "json" / "analysis_draft.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(analysis, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"analysis_draft": out.as_posix(), "shots": len(shots), "theme": theme, "language": lang}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
