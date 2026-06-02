#!/usr/bin/env python3
import argparse
from pathlib import Path
import sys

REQUIRED = {
    '01-project-intake': ['project_brief.yaml', 'creator_profile.md'],
    '02-channel-strategy': ['channel_profile.md', 'content_pillars.md', 'audience_persona.md'],
    '03-topic-research': ['topic_pool.md', 'topic_scores.csv', 'chosen_topic.md'],
    '04-evidence-builder': ['evidence_pack.md', 'fact_claim_register.csv'],
    '05-script-writer': ['hooks.md', 'beat_sheet.md', 'script.md'],
    '06-storyboard-director': ['storyboard.csv', 'shotlist.md', 'subtitle_rhythm.md'],
    '07-aigc-visual-engine': ['prompt_pack.md', 'style_bible.md', 'character_sheet.md', 'world_sheet.md'],
    '08-aigc-voice-engine': ['tts_script.md', 'voice_profile.yaml', 'srt_seed.srt'],
    '09-asset-qc': ['qc_report.md', 'retry_log.csv', 'retry_plan.md'],
    '10-edit-packager': ['edit_pack.md', 'folder_structure.txt', 'final_subtitle.srt'],
    '11-title-cover': ['title_options.md', 'cover_brief.md'],
    '12-release-ops': ['release_pack.md', 'pinned_comment.md', 'publish_checklist.md'],
    '13-review-analyst': ['review_report.md', 'next_actions.md'],
}


def main():
    parser = argparse.ArgumentParser(description='Validate required outputs for a stage.')
    parser.add_argument('stage')
    parser.add_argument('stage_dir')
    args = parser.parse_args()

    required = REQUIRED.get(args.stage)
    if required is None:
        raise SystemExit(f'unknown stage: {args.stage}')

    stage_dir = Path(args.stage_dir)
    missing = [name for name in required if not (stage_dir / name).exists()]
    if missing:
        print('MISSING')
        for name in missing:
            print(name)
        sys.exit(1)

    print('OK')


if __name__ == '__main__':
    main()
