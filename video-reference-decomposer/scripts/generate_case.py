#!/usr/bin/env python3
"""One-command starter pipeline for video-reference decomposition.

This creates a complete renderable draft package for any valid video. The draft
is intentionally conservative; for final delivery, refine analysis_draft.json
into analysis.json after visual review.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent
WORK_DIR_NAME = "_work"
PROJECT_MARKERS = (
    "analysis",
    "report",
    "json",
    "01-analysis",
    "02-report",
    "analysis.json",
    "case_seed.json",
    "json/analysis.json",
    "json/case_seed.json",
)


def run(cmd: List[str]) -> None:
    print("[run] " + " ".join(str(x) for x in cmd))
    p = subprocess.run(cmd, text=True)
    if p.returncode != 0:
        raise SystemExit(p.returncode)


def load_json(path: Path) -> Dict[str, Any]:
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


def sanitize_project_name(name: str) -> str:
    text = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "-", str(name or "").strip())
    text = re.sub(r"\s+", "-", text)
    text = re.sub(r"-{2,}", "-", text).strip(" .-_")
    return text or "video-case"


def is_project_dir(path: Path) -> bool:
    return any((path / marker).exists() for marker in PROJECT_MARKERS)


def is_output_root(path: Path) -> bool:
    if path.name.lower() == "output":
        return True
    if not path.exists() or not path.is_dir():
        return False
    for child in path.iterdir():
        if child.is_dir() and is_project_dir(child):
            return True
    return False


def unique_project_dir(parent: Path, preferred_name: str) -> Path:
    base = sanitize_project_name(preferred_name)
    candidate = parent / base
    if not candidate.exists():
        return candidate
    index = 2
    while True:
        candidate = parent / f"{base}-{index:02d}"
        if not candidate.exists():
            return candidate
        index += 1


def resolve_project_dir(video: Path, out_arg: str, title: str) -> Path:
    requested = Path(out_arg).expanduser().resolve()
    if is_project_dir(requested):
        return requested
    if is_output_root(requested):
        return unique_project_dir(requested, title.strip() or video.stem)
    return requested


def main() -> int:
    ap = argparse.ArgumentParser(description="generate a complete video-reference case package with semantic analysis")
    ap.add_argument("--video", required=True)
    ap.add_argument("--out", required=True, help="project directory or output root; passing an output root creates a new per-video subdirectory")
    ap.add_argument("--title", default="")
    ap.add_argument("--source-platform", default="unknown")
    ap.add_argument("--language", default="auto")
    ap.add_argument("--theme", default="auto")
    ap.add_argument("--sample-count", type=int, default=36)
    ap.add_argument("--scene-threshold", type=float, default=0.32)
    ap.add_argument("--srt", default="")
    ap.add_argument("--transcript", default="")
    ap.add_argument("--asr", choices=["none", "whisper"], default="none")
    ap.add_argument("--copy-mode", choices=["copy", "symlink"], default="copy")
    ap.add_argument("--skip-clips", action="store_true")
    ap.add_argument("--skip-excel", action="store_true")
    ap.add_argument("--md-mode", choices=["one", "three"], default="three")
    ap.add_argument("--skip-report-images", action="store_true")
    ap.add_argument("--accept-draft-as-final", action="store_true", help="copy the automatic draft into analysis.json and render it without semantic analysis")
    ap.add_argument("--semantic-model", default=os.getenv("OPENAI_MODEL") or "gpt-4.1-mini", help="model used by semantic_analysis.py")
    ap.add_argument("--semantic-base-url", default=os.getenv("OPENAI_BASE_URL") or "", help="base url for the multimodal chat-completions endpoint")
    args = ap.parse_args()

    video = Path(args.video).expanduser().resolve()
    project = resolve_project_dir(video, args.out, args.title)

    prep = [
        sys.executable, str(ROOT / "prepare_case.py"),
        "--video", video.as_posix(),
        "--out", project.as_posix(),
        "--source-platform", args.source_platform,
        "--sample-count", str(args.sample_count),
        "--scene-threshold", str(args.scene_threshold),
        "--asr", args.asr,
        "--copy-mode", args.copy_mode,
        "--language", args.language,
        "--theme", args.theme,
    ]
    if args.title:
        prep += ["--title", args.title]
    if args.srt:
        prep += ["--srt", args.srt]
    if args.transcript:
        prep += ["--transcript", args.transcript]
    run(prep)

    draft = project / "json" / "analysis_draft.json"
    run([
        sys.executable, str(ROOT / "draft_analysis.py"),
        "--project", project.as_posix(),
        "--language", args.language,
        "--theme", args.theme,
        "--out", draft.as_posix(),
    ])

    final = project / "json" / "analysis.json"
    if not final.exists():
        if args.accept_draft_as_final:
            shutil.copy2(draft, final)
        else:
            semantic_cmd = [
                sys.executable, str(ROOT / "semantic_analysis.py"),
                "--project", project.as_posix(),
                "--draft-json", draft.as_posix(),
                "--out", final.as_posix(),
                "--language", args.language,
                "--model", args.semantic_model,
            ]
            if args.semantic_base_url:
                semantic_cmd += ["--base-url", args.semantic_base_url]
            run(semantic_cmd)
    analysis_path = final if final.exists() else draft

    validate_cmd = [sys.executable, str(ROOT / "validate_analysis.py"), "--project", project.as_posix(), "--analysis-json", analysis_path.as_posix()]
    if analysis_path == final and not args.accept_draft_as_final:
        validate_cmd.append("--strict")
    run(validate_cmd)

    seed = load_json(find_project_file(project, "case_seed.json"))
    video_rel = seed.get("source_video_project") or ""
    video_path = project / video_rel if video_rel else Path(args.video).expanduser().resolve()
    if not args.skip_clips:
        run([sys.executable, str(ROOT / "split_video.py"), "--video", video_path.as_posix(), "--analysis-json", analysis_path.as_posix(), "--out", (project / "analysis" / "shots-frames").as_posix()])

    render_cmd = [sys.executable, str(ROOT / "render_case.py"), "--project", project.as_posix(), "--analysis-json", analysis_path.as_posix(), "--md-mode", args.md_mode]
    if args.skip_excel:
        render_cmd.append("--skip-excel")
    if args.skip_report_images:
        render_cmd.append("--skip-report-images")
    run(render_cmd)

    markdown_files = [(project / "report" / "md" / "case-report.md").as_posix()] if args.md_mode == "one" else [
        (project / "report" / "md" / "01-case-analysis.md").as_posix(),
        (project / "report" / "md" / "02-shot-storyboard.md").as_posix(),
        (project / "report" / "md" / "03-prompt-pack.md").as_posix(),
    ]
    html_pages = [
        (project / "report" / "html" / "00-overview.html").as_posix(),
        (project / "report" / "html" / "01-style-strategy.html").as_posix(),
        (project / "report" / "html" / "02-shot-breakdown.html").as_posix(),
        (project / "report" / "html" / "03-director-storyboard.html").as_posix(),
        (project / "report" / "html" / "04-prompts-and-paths.html").as_posix(),
    ]

    result = {
        "project": project.as_posix(),
        "analysis": analysis_path.as_posix(),
        "analysis_draft": draft.as_posix(),
        "analysis_final": final.as_posix() if final.exists() else "",
        "html": (project / "report" / "html" / "case-report.html").as_posix(),
        "html_sequence_entry": html_pages[0],
        "html_pages": html_pages,
        "markdown_files": markdown_files,
        "excel_storyboard": "" if args.skip_excel else (project / "report" / "storyboard-script.xlsx").as_posix(),
        "report_images_dir": "" if args.skip_report_images else (project / "report" / "images").as_posix(),
        "prompt_pack": (project / "report").as_posix(),
        "status": "draft-only package generated from analysis_draft.json" if args.accept_draft_as_final else "package generated from semantically grounded analysis.json",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
