#!/usr/bin/env python3
"""
Validate ImageDecode prompts for the 7 required dimensions.

Usage:
  python3 -S scripts/prompt_validator.py prompt.txt
  cat prompt.txt | python3 -S scripts/prompt_validator.py --json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DIMENSIONS = {
    "style_anchor": {
        "label": "风格锚",
        "patterns": [
            r"风格锚", r"style anchor", r"kodak", r"fujifilm", r"cinestill",
            r"film", r"lens", r"camera", r"render", r"risograph", r"offset",
            r"ui", r"dashboard", r"glassmorphism", r"clay", r"3d",
        ],
        "suggestion": "加入可执行风格锚：胶片/相机/镜头/媒介/渲染/设计系统。",
    },
    "subject": {
        "label": "主体",
        "patterns": [
            r"主体", r"subject", r"character", r"person", r"product", r"bottle",
            r"object", r"人物", r"产品", r"物体", r"wearing", r"holding", r"centered",
        ],
        "suggestion": "补充主体是谁/是什么，以及表情、动作、衣着、道具、状态。",
    },
    "composition": {
        "label": "构图",
        "patterns": [
            r"构图", r"composition", r"layout", r"vertical", r"horizontal", r"square",
            r"ratio", r"3:4", r"4:5", r"16:9", r"1:1", r"top", r"bottom",
            r"center", r"left", r"right", r"俯拍", r"平视", r"竖版", r"横版",
        ],
        "suggestion": "补充画幅比例、版面层级、视角、主体位置、留白和裁切。",
    },
    "lighting": {
        "label": "光影",
        "patterns": [
            r"光影", r"lighting", r"light", r"shadow", r"softbox", r"window light",
            r"flash", r"backlight", r"rim light", r"neon", r"glow", r"色温",
            r"高光", r"阴影", r"reflection", r"matte", r"glossy",
        ],
        "suggestion": "补充光源方向、软硬、色温、阴影和材质反光。",
    },
    "text_literals": {
        "label": "文字",
        "patterns": [
            r"文字", r"text", r"headline", r"title", r"subtitle", r"caption",
            r"label", r"\"[^\"]+\"", r"“[^”]+”", r"'[^']+'", r"no text",
        ],
        "suggestion": "需要出现的文字请用引号写成字面量；无文字则写 no text。",
    },
    "mood": {
        "label": "情绪氛围",
        "patterns": [
            r"情绪", r"氛围", r"mood", r"atmosphere", r"anchored by",
            r"vibe", r"season", r"spring", r"summer", r"winter", r"guochao",
            r"国潮", r"仙气", r"科技", r"松弛", r"cozy", r"futuristic",
        ],
        "suggestion": "将抽象氛围词配上具体名词锚点：地点、季节、道具、材质或文化符号。",
    },
    "negative_prompts": {
        "label": "否定词",
        "patterns": [
            r"否定词", r"negative", r"\bno\s+[a-z0-9-]+", r"without\s+[a-z0-9-]+",
            r"不要", r"避免",
        ],
        "suggestion": "在 prompt 末尾集中加入 no ... 否定词。",
    },
}

ABSTRACT_WORDS = ["高级感", "氛围感", "爆款", "真实", "好看", "精致", "realistic", "beautiful", "premium", "cinematic"]
QUOTE_PATTERNS = [r"\"[^\"]+\"", r"“[^”]+”", r"'[^']+'"]


def _contains_any(text: str, patterns: list[str]) -> bool:
    return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)


def validate_prompt(text: str) -> dict:
    normalized = text.strip()
    result = {
        "pass": False,
        "score": 0,
        "max_score": len(DIMENSIONS),
        "present": [],
        "missing": [],
        "warnings": [],
        "suggestions": [],
    }

    if not normalized:
        result["warnings"].append("输入为空。")
        result["suggestions"].append("请提供需要校验的 prompt 文本。")
        return result

    for key, spec in DIMENSIONS.items():
        if _contains_any(normalized, spec["patterns"]):
            result["present"].append(spec["label"])
        else:
            result["missing"].append(spec["label"])
            result["suggestions"].append(spec["suggestion"])

    result["score"] = len(result["present"])
    result["pass"] = result["score"] == len(DIMENSIONS)

    lowered = normalized.lower()
    no_positions = [m.start() for m in re.finditer(r"\bno\s+[a-z0-9-]+", lowered)]
    if no_positions:
        last_no_ratio = no_positions[-1] / max(1, len(lowered))
        if last_no_ratio < 0.55:
            result["warnings"].append("未检测到位于文本末尾区域的 no ... 否定词；建议集中放在 prompt 末尾。")
    elif "否定词" not in normalized and "不要" not in normalized:
        result["warnings"].append("未检测到明确的 no ... 否定词。")

    if re.search(r"文字|text|headline|title|subtitle|caption|label", normalized, re.IGNORECASE):
        has_quote = any(re.search(pattern, normalized) for pattern in QUOTE_PATTERNS)
        if not has_quote and not re.search(r"no text|无文字|不出现文字", normalized, re.IGNORECASE):
            result["warnings"].append("检测到文字需求，但未发现引号字面量。")
            result["suggestions"].append("把需要出现的文字写成 " + '"字面量"' + "。")

    abstract_hits = [word for word in ABSTRACT_WORDS if word.lower() in lowered]
    if abstract_hits:
        result["warnings"].append("检测到抽象词：" + ", ".join(abstract_hits) + "。请补充器材、材质、地点、光源等具体锚点。")

    return result


def read_input(path: str | None) -> str:
    if path:
        return Path(path).read_text(encoding="utf-8")
    return sys.stdin.read()


def print_human(report: dict) -> None:
    status = "PASS" if report["pass"] else "NEEDS WORK"
    print(f"ImageDecode prompt validation: {status}")
    print(f"Score: {report['score']}/{report['max_score']}")
    print("Present: " + (", ".join(report["present"]) if report["present"] else "none"))
    print("Missing: " + (", ".join(report["missing"]) if report["missing"] else "none"))
    if report["warnings"]:
        print("Warnings:")
        for item in report["warnings"]:
            print(f"- {item}")
    if report["suggestions"]:
        print("Suggestions:")
        for item in dict.fromkeys(report["suggestions"]):
            print(f"- {item}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an ImageDecode prompt for 7 dimensions.")
    parser.add_argument("path", nargs="?", help="Prompt text file. Reads stdin when omitted.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()

    try:
        text = read_input(args.path)
    except OSError as exc:
        print(f"Could not read input: {exc}", file=sys.stderr)
        return 2

    report = validate_prompt(text)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_human(report)
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
