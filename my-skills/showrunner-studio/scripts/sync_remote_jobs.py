#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from pathlib import Path


def load_json(path: str | Path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def save_json(path: str | Path, payload):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding='utf-8')
    return target


def get_by_path(payload, dotted_path, default=None):
    current = payload
    for part in (dotted_path or '').split('.'):
        if not part:
            continue
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return default
    return current


def poll(url: str):
    req = urllib.request.Request(url=url, method='GET')
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode('utf-8'))


def main() -> None:
    parser = argparse.ArgumentParser(description='Poll async provider jobs from a tasks artifact')
    parser.add_argument('tasks_file')
    parser.add_argument('--status-endpoint', required=True, help='Use {job_id} as placeholder')
    parser.add_argument('--job-id-field', default='remote_job_id')
    parser.add_argument('--status-path', default='status')
    parser.add_argument('--success-status', action='append', default=['succeeded', 'completed', 'success', 'done'])
    parser.add_argument('--failure-status', action='append', default=['failed', 'error', 'rejected'])
    args = parser.parse_args()

    tasks_payload = load_json(args.tasks_file)
    summary = {'polled': 0, 'succeeded': 0, 'failed': 0, 'running': 0, 'tasks': []}
    for task in tasks_payload.get('tasks', []):
        if task.get('status') not in {'submitted', 'running'}:
            continue
        job_id = task.get(args.job_id_field)
        if not job_id:
            continue
        response = poll(args.status_endpoint.replace('{job_id}', str(job_id)))
        remote_status = str(get_by_path(response, args.status_path, response.get('status')) or 'submitted').lower()
        summary['polled'] += 1
        item = {'task_id': task['task_id'], 'remote_job_id': job_id, 'remote_status': remote_status}
        if remote_status in {s.lower() for s in args.success_status}:
            task['status'] = 'succeeded'
            summary['succeeded'] += 1
        elif remote_status in {s.lower() for s in args.failure_status}:
            task['status'] = 'failed'
            summary['failed'] += 1
        else:
            task['status'] = 'running'
            summary['running'] += 1
        summary['tasks'].append(item)
    save_json(args.tasks_file, tasks_payload)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
