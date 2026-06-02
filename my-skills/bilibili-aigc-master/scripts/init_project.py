#!/usr/bin/env python3
import argparse
from datetime import datetime, timezone
from pathlib import Path
import yaml

STAGE_DIRS = [
    '01-intake', '02-strategy', '03-topic', '04-evidence', '05-script',
    '06-storyboard', '07-visual', '08-voice', '09-qc', '10-edit',
    '11-title-cover', '12-release', '13-review'
]

STATE_TEMPLATE = {
    'project_id': '',
    'project_name': '',
    'current_stage': '01-project-intake',
    'primary_goal': '',
    'video_duration_seconds': 180,
    'content_type': 'knowledge-explainer',
    'status': 'init',
    'latest_passed_stage': None,
    'versions': {
        '01-project-intake': 'v0',
        '02-channel-strategy': 'v0',
        '03-topic-research': 'v0',
        '04-evidence-builder': 'v0',
        '05-script-writer': 'v0',
        '06-storyboard-director': 'v0',
        '07-aigc-visual-engine': 'v0',
        '08-aigc-voice-engine': 'v0',
        '09-asset-qc': 'v0',
        '10-edit-packager': 'v0',
        '11-title-cover': 'v0',
        '12-release-ops': 'v0',
        '13-review-analyst': 'v0',
    },
    'gates': {'compliance': 'pending', 'quality': 'pending'},
    'updated_at': '',
}


def main():
    parser = argparse.ArgumentParser(description='Initialize a Bilibili AIGC project runtime folder.')
    parser.add_argument('project_id')
    parser.add_argument('--name', default='')
    parser.add_argument('--goal', default='')
    parser.add_argument('--duration', type=int, default=180)
    parser.add_argument('--content-type', default='knowledge-explainer')
    parser.add_argument('--base', default='runtime/projects')
    args = parser.parse_args()

    if not 60 <= args.duration <= 300:
        raise SystemExit('duration must be between 60 and 300 seconds')

    root = Path(args.base) / args.project_id
    root.mkdir(parents=True, exist_ok=True)
    for stage in STAGE_DIRS:
        (root / stage).mkdir(exist_ok=True)

    state = dict(STATE_TEMPLATE)
    state['project_id'] = args.project_id
    state['project_name'] = args.name or args.project_id
    state['primary_goal'] = args.goal
    state['video_duration_seconds'] = args.duration
    state['content_type'] = args.content_type
    state['updated_at'] = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')

    with (root / 'project_state.yaml').open('w', encoding='utf-8') as f:
        yaml.safe_dump(state, f, allow_unicode=True, sort_keys=False)

    manifest = {'project_id': args.project_id, 'entries': []}
    with (root / 'run_manifest.yaml').open('w', encoding='utf-8') as f:
        yaml.safe_dump(manifest, f, allow_unicode=True, sort_keys=False)

    print(root)


if __name__ == '__main__':
    main()
