#!/usr/bin/env python3
import json
import sys
from pathlib import Path


def extract_titles(path: Path):
    titles = []
    for raw in path.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if line.startswith('- title text:'):
            titles.append(line.split(':', 1)[1].strip())
    return titles


def main() -> int:
    if len(sys.argv) != 3:
        print('Usage: build_release_metadata.py <title_options.md> <output.json>')
        return 1
    title_path = Path(sys.argv[1])
    output = Path(sys.argv[2])
    if not title_path.exists():
        print(f'Missing title options: {title_path}')
        return 1
    titles = extract_titles(title_path)
    payload = {
        'primary_title': titles[0],
        'backup_titles': titles[1:4],
        'description': '[fill structured description]',
        'tags': ['B站', 'AIGC', '视频'],
        'topics': ['内容包装', '视频制作'],
        'aigc_disclosure': '[fill disclosure text if needed]',
        'publish_window': '[fill preferred publish window]'
    }
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Wrote {output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
