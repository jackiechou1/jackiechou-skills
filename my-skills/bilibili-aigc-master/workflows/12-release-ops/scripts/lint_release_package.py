#!/usr/bin/env python3
import sys
from pathlib import Path


RELEASE_HEADINGS = ['## Primary Title', '## Backup Titles', '## Description', '## Tags and Topics', '## AIGC Disclosure', '## Publishing Strategy', '## First Hour Interaction', '## Risk Notes']
CHECKLIST_HEADINGS = ['## Before Publish', '## At Publish', '## First Hour']


def main() -> int:
    if len(sys.argv) != 4:
        print('Usage: lint_release_package.py <release_pack.md> <pinned_comment.md> <publish_checklist.md>')
        return 1
    release_pack = Path(sys.argv[1])
    pinned = Path(sys.argv[2])
    checklist = Path(sys.argv[3])
    release_text = release_pack.read_text(encoding='utf-8')
    pinned_text = pinned.read_text(encoding='utf-8').strip()
    checklist_text = checklist.read_text(encoding='utf-8')
    missing = [h for h in RELEASE_HEADINGS if h not in release_text] + [h for h in CHECKLIST_HEADINGS if h not in checklist_text]
    if 'disclosure' not in release_text.lower() and 'AIGC Disclosure' not in release_text:
        missing.append('aigc disclosure content')
    if len(pinned_text) < 40:
        missing.append('meaningful pinned comment content')
    if missing:
        print('Release package issues:')
        for item in missing:
            print(f'- {item}')
        return 2
    print('Release package structure looks valid')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
