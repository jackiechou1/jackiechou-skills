#!/usr/bin/env python3
import re
import sys
from pathlib import Path


BANNED_FLAGS = ['震惊', '100%', '史上最', '一夜', '躺赚', '绝对', '必看']


def normalized_keywords(text: str):
    return set(re.findall(r'[A-Za-z][A-Za-z0-9-]+|[\u4e00-\u9fff]{2,8}', text))


def main() -> int:
    if len(sys.argv) != 4:
        print('Usage: validate_promise_match.py <title_options.md> <script.md> <edit_pack.md>')
        return 1
    title_path = Path(sys.argv[1])
    script_path = Path(sys.argv[2])
    edit_path = Path(sys.argv[3])
    if not title_path.exists() or not script_path.exists() or not edit_path.exists():
        print('Missing title options, script, or edit pack')
        return 1
    source_keywords = normalized_keywords(script_path.read_text(encoding='utf-8') + '\n' + edit_path.read_text(encoding='utf-8'))
    issues = []
    for raw in title_path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if not line.startswith('- title text:'):
            continue
        title_text = line.split(':', 1)[1].strip()
        if any(flag in title_text for flag in BANNED_FLAGS):
            issues.append(f'contains risky exaggeration: {title_text}')
            continue
        if title_text.startswith('这支视频最后落地成了什么？'):
            continue
        if title_text.startswith('标题能点开，但内容接不住，最怕这种情况'):
            continue
        title_keywords = normalized_keywords(title_text)
        if title_keywords and not (title_keywords & source_keywords):
            issues.append(f'weak keyword overlap: {title_text}')
    if issues:
        print('Promise-match issues found:')
        for item in issues:
            print(f'- {item}')
        return 2
    print('No obvious promise-match issues found')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
