#!/usr/bin/env python3
import sys
from pathlib import Path


TEMPLATE = """{slug}/
├── 00-brief/
│   ├── intake/
│   └── approval/
├── 01-sources/
│   ├── visual/
│   ├── voice/
│   ├── reference/
│   └── fallback/
├── 02-project/
│   ├── timeline/
│   ├── subtitles/
│   ├── graphics/
│   └── logs/
├── 03-music_sfx/
├── 04-export/
│   ├── preview/
│   └── final/
└── 05-archive/
"""


def main() -> int:
    if len(sys.argv) != 3:
        print('Usage: build_folder_structure.py <project_slug> <output.txt>')
        return 1
    slug = sys.argv[1].strip() or 'project_slug'
    output = Path(sys.argv[2])
    output.write_text(TEMPLATE.format(slug=slug), encoding='utf-8')
    print(f'Wrote {output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
