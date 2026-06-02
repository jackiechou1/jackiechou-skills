#!/usr/bin/env python3
import csv
import sys
from pathlib import Path


def score_title(text: str):
    length = len(text)
    click = 8 if 10 <= length <= 24 else 6
    clarity = 8 if '?' not in text or length <= 22 else 7
    truth = 7
    if any(flag in text for flag in ['震惊', '100%', '史上最', '躺赚']):
        truth = 3
    return click, clarity, truth, length


def main() -> int:
    if len(sys.argv) != 3:
        print('Usage: score_title_set.py <title_options.md> <output.csv>')
        return 1
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    if not src.exists():
        print(f'Missing title options: {src}')
        return 1
    current_direction = ''
    rows = []
    title_id = ''
    for raw in src.read_text(encoding='utf-8').splitlines():
        line = raw.strip()
        if line.startswith('## '):
            current_direction = line.replace('## ', '').strip()
        elif line.startswith('### Title '):
            title_id = line.replace('### ', '').strip()
        elif line.startswith('- title text:'):
            title_text = line.split(':', 1)[1].strip()
            click, clarity, truth, length = score_title(title_text)
            rows.append({'title_id': title_id, 'title_text': title_text, 'direction': current_direction, 'click_score': click, 'clarity_score': clarity, 'truthfulness_score': truth, 'notes': f'length={length}'})
    with dst.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f'Wrote {dst}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
