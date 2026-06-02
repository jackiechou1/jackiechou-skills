#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


def save_json(path: str | Path, payload):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding='utf-8')
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description='Write an external success or failure into a result manifest')
    parser.add_argument('project_dir')
    parser.add_argument('task_id')
    parser.add_argument('--status', default='succeeded', choices=['succeeded', 'failed'])
    parser.add_argument('--kind', choices=['image', 'video'])
    parser.add_argument('--output-path')
    parser.add_argument('--metadata-path')
    parser.add_argument('--public-url')
    parser.add_argument('--note')
    parser.add_argument('--retryable', action='store_true')
    args = parser.parse_args()

    kind = args.kind or ('image' if args.task_id.startswith('img-') else 'video')
    payload = {
        'task_id': args.task_id,
        'kind': kind,
        'status': args.status,
        'output_path': args.output_path,
        'metadata_path': args.metadata_path,
        'payload': {
            'public_url': args.public_url,
            'note': args.note,
            'retryable': args.retryable,
        },
    }
    out = Path(args.project_dir) / '80_queue' / 'results' / f'{args.task_id}.{args.status}.json'
    save_json(out, payload)
    print(json.dumps({'result_manifest': str(out)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
