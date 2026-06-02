#!/usr/bin/env python3
import csv
import re
import sys
from pathlib import Path


STOPWORDS = {'the', 'and', 'that', 'this', 'with', 'from', 'into', 'your', 'about', '我们', '你们', '他们', '这个', '那个', '一个', '因为', '所以', '然后'}


def main() -> int:
    if len(sys.argv) != 3:
        print('Usage: extract_cover_keywords.py <script.md> <output.csv>')
        return 1
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    if not src.exists():
        print(f'Missing script: {src}')
        return 1
    tokens = re.findall(r'[A-Za-z][A-Za-z0-9-]+|[\u4e00-\u9fff]{2,8}', src.read_text(encoding='utf-8'))
    keywords = []
    for token in tokens:
        if token.lower() in STOPWORDS:
            continue
        if token not in keywords:
            keywords.append(token)
    keywords = keywords[:8] or ['B站', 'AIGC', '交付']
    with dst.open('w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['slot', 'keyword', 'use_case', 'visual_role'])
        for idx, keyword in enumerate(keywords, start=1):
            writer.writerow([idx, keyword, 'cover copy or prop cue', 'primary' if idx == 1 else 'support'])
    print(f'Wrote {dst}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
