#!/usr/bin/env python3
import sys
from pathlib import Path


REQUIRED_HEADINGS = [
    '## Project Overview',
    '## Runtime Budget',
    '## Rough Cut Assembly',
    '## Shot to Asset Map',
    '## Voice to Visual Alignment',
    '## On-screen Text Plan',
    '## Transition and Pacing Rules',
    '## BGM and SFX Notes',
    '## Risks and Fallbacks',
]


def main() -> int:
    if len(sys.argv) != 2:
        print('Usage: validate_edit_pack.py <edit_pack.md>')
        return 1
    path = Path(sys.argv[1])
    if not path.exists():
        print(f'Missing edit pack: {path}')
        return 1
    text = path.read_text(encoding='utf-8')
    missing = [heading for heading in REQUIRED_HEADINGS if heading not in text]
    if missing:
        print('Missing headings:')
        for heading in missing:
            print(f'- {heading}')
        return 2
    print('Edit pack structure looks valid')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
