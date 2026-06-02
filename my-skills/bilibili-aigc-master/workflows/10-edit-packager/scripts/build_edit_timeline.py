#!/usr/bin/env python3
import csv
import sys
from pathlib import Path


def parse_tts_chunks(path: Path):
    chunks = []
    chunk_id = None
    duration = ''
    for raw_line in path.read_text(encoding='utf-8').splitlines():
        line = raw_line.strip()
        if line.startswith('## Chunk '):
            if chunk_id:
                chunks.append((chunk_id, duration or ''))
            chunk_id = line.replace('## Chunk ', '').strip()
            duration = ''
        elif line.startswith('- estimated duration:'):
            duration = line.split(':', 1)[1].strip().rstrip('s')
    if chunk_id:
        chunks.append((chunk_id, duration or ''))
    return chunks


def main() -> int:
    if len(sys.argv) != 4:
        print('Usage: build_edit_timeline.py <storyboard.csv> <tts_script.md> <output.csv>')
        return 1
    storyboard = Path(sys.argv[1])
    tts_script = Path(sys.argv[2])
    output = Path(sys.argv[3])
    if not storyboard.exists() or not tts_script.exists():
        print('Missing storyboard or tts script')
        return 1
    with storyboard.open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    chunks = parse_tts_chunks(tts_script)
    fields = ['sequence_no', 'shot_id', 'shot_title', 'linked_chunk_id', 'target_duration_sec', 'primary_asset_source', 'fallback_source', 'transition_note', 'subtitle_mode']
    with output.open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for idx, row in enumerate(rows, start=1):
            chunk_id, _ = chunks[idx - 1] if idx - 1 < len(chunks) else ('', '')
            writer.writerow({
                'sequence_no': idx,
                'shot_id': row.get('shot_id') or f'S{idx:02d}',
                'shot_title': row.get('shot_title') or row.get('purpose') or f'shot {idx}',
                'linked_chunk_id': chunk_id,
                'target_duration_sec': row.get('duration') or row.get('duration_sec') or '5',
                'primary_asset_source': row.get('asset_hint') or '[fill primary asset]',
                'fallback_source': row.get('fallback_asset') or '[fill fallback asset]',
                'transition_note': row.get('transition') or 'hard cut unless beat shift needs bridge',
                'subtitle_mode': row.get('subtitle_mode') or 'standard',
            })
    print(f'Wrote {output}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
