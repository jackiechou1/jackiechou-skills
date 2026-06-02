#!/usr/bin/env python3
import sys
from pathlib import Path


TEMPLATE = """# Publish Checklist

## Before Publish
- [ ] confirm primary title and backup title order
- [ ] confirm cover export version
- [ ] confirm description and tag set
- [ ] confirm aigc disclosure wording
- [ ] confirm subtitle and audio sanity

## At Publish
- [ ] upload final render
- [ ] paste description and metadata
- [ ] post pinned comment
- [ ] verify the public page once live

## First Hour
- [ ] check title promise confusion
- [ ] answer top comments or misunderstandings
- [ ] verify live subtitle and volume quality
"""


def main() -> int:
    if len(sys.argv) != 2:
        print('Usage: build_publish_checklist.py <output.md>')
        return 1
    output = Path(sys.argv[1])
    output.write_text(TEMPLATE, encoding='utf-8')
    print(f'Wrote {output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
