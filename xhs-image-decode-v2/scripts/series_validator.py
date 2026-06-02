#!/usr/bin/env python3
"""
Validate ImageDecode xiaohongshu/Plog series delivery packs.

Usage:
  python scripts/series_validator.py series_pack.md
  cat series_pack.md | python scripts/series_validator.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED = {
    "project": {
        "label": "项目理解",
        "tokens": ["项目理解", "project understanding", "主题", "内容类型", "content purpose"],
        "suggestion": "补充主题、账号/品牌气质、目标人群、内容目的、图片数量和尺寸。",
    },
    "visual_dna": {
        "label": "视觉 DNA",
        "tokens": ["视觉 dna", "visual dna", "风格锚", "style anchor"],
        "suggestion": "补充视觉 DNA：风格锚、色彩、构图、光影、字体、材质、氛围、否定词。",
    },
    "canvas": {
        "label": "画幅尺寸",
        "tokens": ["1080x1440", "1080 x 1440", "1080×1440", "3:4", "竖版", "vertical"],
        "suggestion": "补充统一画幅和尺寸，例如 1080x1440 px, 3:4 vertical。",
    },
    "color_system": {
        "label": "色彩系统",
        "tokens": ["色彩", "色盘", "主色", "color palette", "cream", "beige", "cinnabar"],
        "suggestion": "补充主色、辅助色和强调色，并说明哪些颜色必须固定。",
    },
    "composition_system": {
        "label": "构图系统",
        "tokens": ["构图", "标题区", "主体区", "留白", "composition", "layout"],
        "suggestion": "补充标题区、主体区、注释区、视角、镜头距离和留白规则。",
    },
    "lighting_system": {
        "label": "光影系统",
        "tokens": ["光影", "光源", "色温", "阴影", "lighting", "window light", "soft light", "shadow"],
        "suggestion": "补充光源方向、色温、软硬、反差和阴影规则。",
    },
    "typography_system": {
        "label": "字体/文字系统",
        "tokens": ["字体", "文字系统", "标题", "字面量", "typography", "headline", "literal text"],
        "suggestion": "补充标题、副标题、标签、注释的层级和位置；需要出现的字用引号。",
    },
    "material_system": {
        "label": "材质系统",
        "tokens": ["材质", "texture", "linen", "wood", "paper", "glass", "metal", "亚麻", "木", "纸", "玻璃"],
        "suggestion": "补充材质锚点，例如木桌、亚麻、纸张、玻璃、金属、屏幕。",
    },
    "storyboard": {
        "label": "Storyboard",
        "tokens": ["storyboard", "页面角色", "页码"],
        "suggestion": "补充 Storyboard 表格，每页包含页码、页面角色、画面内容、文字、构图和变化点。",
    },
    "master_prompt": {
        "label": "统一母版 Prompt",
        "tokens": ["统一母版", "master prompt", "master visual dna", "母版 prompt"],
        "suggestion": "补充统一母版 prompt，集中写所有页面共用的视觉 DNA。",
    },
    "page_prompts": {
        "label": "分页 Prompt",
        "tokens": ["分页 prompt", "### 图", "page variable", "page role"],
        "suggestion": "补充每一页的独立 prompt，并让每页继承母版 DNA。",
    },
    "variables": {
        "label": "可替换变量表",
        "tokens": ["可替换变量", "变量表", "替换方向", "variable table"],
        "suggestion": "补充变量表：主体、场景、文案、道具、强调色，以及不可改变项。",
    },
    "negative_prompts": {
        "label": "统一否定词",
        "tokens": ["统一否定词", "negative prompts", "no watermark", "no extra text", "no distorted"],
        "suggestion": "补充统一否定词，并放在母版和每页 prompt 的末尾。",
    },
    "consistency_check": {
        "label": "一致性检查",
        "tokens": ["一致性检查", "consistency check", "画幅是否统一", "色盘是否统一"],
        "suggestion": "补充一致性检查：画幅、色盘、光源、字体、材质、页面角色、随机文字/水印。",
    },
    "publish_check": {
        "label": "发布前检查",
        "tokens": ["发布前检查", "缩略图", "thumbnail", "文字不贴边", "封面标题"],
        "suggestion": "补充发布前检查：缩略图可读、文字不贴边、比例统一、每页一个目标、结尾 CTA。",
    },
}

QUOTE_RE = re.compile(r'"[^"]+"|“[^”]+”|\'[^\']+\'')
NO_RE = re.compile(r"\bno\s+[a-z0-9-]+", re.IGNORECASE)
PAGE_LINE_PATTERNS = [
    re.compile(r"^\s*#{1,4}\s*图\s*(\d+)", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^\s*#{1,4}\s*page\s*(\d+)", re.IGNORECASE | re.MULTILINE),
    re.compile(r"^\s*\|\s*(\d+)\s*\|", re.MULTILINE),
]


def contains_token(text_lower: str, tokens: list[str]) -> bool:
    return any(token.lower() in text_lower for token in tokens)


def count_pages(text: str) -> int:
    pages: set[int] = set()
    for pattern in PAGE_LINE_PATTERNS:
        for match in pattern.finditer(text):
            try:
                number = int(match.group(1))
            except ValueError:
                continue
            if 1 <= number <= 30:
                pages.add(number)
    return len(pages)


def validate_series(text: str) -> dict:
    normalized = text.strip()
    text_lower = normalized.lower()
    report = {
        "pass": False,
        "score": 0,
        "max_score": len(REQUIRED),
        "present": [],
        "missing": [],
        "page_count_detected": 0,
        "warnings": [],
        "suggestions": [],
    }

    if not normalized:
        report["warnings"].append("输入为空。")
        report["suggestions"].append("请提供需要校验的小红书/Plog 系列物料包文本。")
        return report

    for spec in REQUIRED.values():
        if contains_token(text_lower, spec["tokens"]):
            report["present"].append(spec["label"])
        else:
            report["missing"].append(spec["label"])
            report["suggestions"].append(spec["suggestion"])

    pages = count_pages(normalized)
    report["page_count_detected"] = pages
    if pages < 3:
        report["warnings"].append("检测到的页数少于 3；系列交付通常需要至少 6-9 页或用户指定页数。")
        report["suggestions"].append("在 Storyboard 和分页 Prompt 中明确每一页，例如 图 1、图 2、图 3。")

    if any(word in normalized for word in ["文字", "标题", "headline", "literal text", "caption", "label"]):
        if not QUOTE_RE.search(normalized):
            report["warnings"].append("检测到文字/标题需求，但未发现引号字面量。")
            report["suggestions"].append("把需要出现在图片里的文字写成引号字面量，例如 \"自由职业者的一天\"。")

    no_matches = list(NO_RE.finditer(normalized))
    if no_matches and no_matches[-1].start() / max(1, len(normalized)) < 0.45:
        report["warnings"].append("no ... 否定词出现位置偏前；建议统一集中在母版和分页 prompt 末尾。")

    report["score"] = len(report["present"])
    report["pass"] = report["score"] == report["max_score"] and pages >= 3
    report["suggestions"] = list(dict.fromkeys(report["suggestions"]))
    return report


def read_input(path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8")
    return sys.stdin.read()


def print_human(report: dict) -> None:
    status = "PASS" if report["pass"] else "NEEDS WORK"
    print(f"ImageDecode series validation: {status}")
    print(f"Score: {report['score']}/{report['max_score']}")
    print(f"Detected pages: {report['page_count_detected']}")
    print("Present: " + (", ".join(report["present"]) if report["present"] else "none"))
    print("Missing: " + (", ".join(report["missing"]) if report["missing"] else "none"))
    if report["warnings"]:
        print("Warnings:")
        for item in report["warnings"]:
            print(f"- {item}")
    if report["suggestions"]:
        print("Suggestions:")
        for item in report["suggestions"]:
            print(f"- {item}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an ImageDecode xiaohongshu/Plog series delivery pack.")
    parser.add_argument("path", nargs="?", help="Series pack markdown file. Reads stdin when omitted.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()

    try:
        text = read_input(args.path)
    except OSError as exc:
        print(f"Could not read input: {exc}", file=sys.stderr)
        return 2

    report = validate_series(text)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human(report)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
