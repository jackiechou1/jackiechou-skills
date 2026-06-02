#!/usr/bin/env python3
import re
import sys
from pathlib import Path


def wrap_text(text: str) -> str:
    text = re.sub(r'\s+', ' ', text).strip()
    if len(text) <= 22:
        return text
    for mark in ['，', '。', '！', '？', ',', ';', ':']:
        pos = text.find(mark)
        if 6 <= pos <= 22:
            left = text[:pos + 1].strip()
            right = text[pos + 1:].strip()
            if right:
                return left + '\n' + right
    if ' ' in text:
        parts = text.split()
        midpoint = max(1, len(parts) // 2)
        return ' '.join(parts[:midpoint]) + '\n' + ' '.join(parts[midpoint:])
    midpoint = min(18, max(8, len(text) // 2))
    return text[:midpoint].strip() + '\n' + text[midpoint:].strip()


def parse_srt_blocks(content: str):
    blocks = re.split(r'\n\s*\n', content.strip())
    parsed = []
    for block in blocks:
        lines = [line.rstrip() for line in block.splitlines() if line.strip()]
        if len(lines) < 3:
            continue
        parsed.append((lines[0], lines[1], ' '.join(lines[2:])))
    return parsed


def main() -> int:
    if len(sys.argv) != 3:
        print('Usage: finalize_subtitles.py <srt_seed.srt> <final_subtitle.srt>')
        return 1
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    if not src.exists():
        print(f'Missing seed subtitle: {src}')
        return 1
    blocks = parse_srt_blocks(src.read_text(encoding='utf-8'))
    if not blocks:
        print('No subtitle blocks found')
        return 1
    out_lines = []
    for index, timing, text in blocks:
        out_lines.append(str(index))
        out_lines.append(timing)
        out_lines.append(wrap_text(text))
        out_lines.append('')
    dst.write_text('\n'.join(out_lines).rstrip() + '\n', encoding='utf-8')
    print(f'Wrote {dst}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
