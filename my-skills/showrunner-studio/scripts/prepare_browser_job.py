#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path


def load_json(path: str | Path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def save_json(path: str | Path, payload):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding='utf-8')
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description='Export a claimed queue item into a browser worker job spec')
    parser.add_argument('claim_file')
    parser.add_argument('--entry-url')
    parser.add_argument('--platform')
    parser.add_argument('--out')
    args = parser.parse_args()

    claim = load_json(args.claim_file)
    task_id = claim['task_id']
    out = Path(args.out) if args.out else Path(args.claim_file).with_name(f'{task_id}.browser-job.json')
    payload = {
        'task_id': task_id,
        'kind': claim.get('kind'),
        'provider': claim.get('provider'),
        'claim_file': str(Path(args.claim_file).resolve()),
        'entry_url': args.entry_url or claim.get('browser', {}).get('entry_url'),
        'browser_profile': {
            'platform': args.platform or claim.get('browser', {}).get('profile', {}).get('platform'),
            **(claim.get('browser', {}).get('profile') or {}),
        },
        'action': {
            'type': 'submit_generation_task',
            'request': claim.get('request', {}),
            'expected_output': claim.get('expected_output'),
        },
    }
    save_json(out, payload)
    print(json.dumps({'browser_job': str(out)}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
