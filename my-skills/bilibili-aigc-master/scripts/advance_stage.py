#!/usr/bin/env python3
import argparse
from datetime import datetime, timezone
from pathlib import Path
import yaml

ORDER = [
    '01-project-intake',
    '02-channel-strategy',
    '03-topic-research',
    '04-evidence-builder',
    '05-script-writer',
    '06-storyboard-director',
    '07-aigc-visual-engine',
    '08-aigc-voice-engine',
    '09-asset-qc',
    '10-edit-packager',
    '11-title-cover',
    '12-release-ops',
    '13-review-analyst',
]
STATUS_MAP = {
    '01-project-intake': 'intake_done',
    '02-channel-strategy': 'strategy_done',
    '03-topic-research': 'topic_done',
    '04-evidence-builder': 'evidence_done',
    '05-script-writer': 'script_done',
    '06-storyboard-director': 'storyboard_done',
    '07-aigc-visual-engine': 'visual_done',
    '08-aigc-voice-engine': 'voice_done',
    '09-asset-qc': 'qc_done',
    '10-edit-packager': 'edit_done',
    '11-title-cover': 'title_cover_done',
    '12-release-ops': 'release_done',
    '13-review-analyst': 'review_done',
}


def bump(version):
    if not version.startswith('v'):
        return 'v1'
    try:
        return f"v{int(version[1:]) + 1}"
    except ValueError:
        return 'v1'


def main():
    parser = argparse.ArgumentParser(description='Advance or hold a project stage.')
    parser.add_argument('state_file')
    parser.add_argument('--result', choices=['pass', 'rework', 'block'], required=True)
    parser.add_argument('--notes', default='')
    args = parser.parse_args()

    state_path = Path(args.state_file)
    state = yaml.safe_load(state_path.read_text(encoding='utf-8'))
    current = state['current_stage']
    idx = ORDER.index(current)
    state['gates'] = state.get('gates', {})
    state['gates']['quality'] = args.result
    state['gates']['compliance'] = state['gates'].get('compliance', 'pending')

    if args.result == 'pass':
        state['latest_passed_stage'] = current
        state['status'] = STATUS_MAP[current]
        if idx < len(ORDER) - 1:
            state['current_stage'] = ORDER[idx + 1]
    elif args.result == 'rework':
        versions = state.setdefault('versions', {})
        versions[current] = bump(versions.get(current, 'v0'))
    else:
        state['status'] = 'blocked'

    state['updated_at'] = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    state_path.write_text(yaml.safe_dump(state, allow_unicode=True, sort_keys=False), encoding='utf-8')
    print(state['current_stage'])


if __name__ == '__main__':
    main()
