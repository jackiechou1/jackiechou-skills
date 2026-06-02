# Analysis JSON schema

Create `analysis.json` in the project root after inspecting the prepared frames and transcripts. `analysis_draft.json` is generated automatically and can be edited into the final file.

The renderer is forgiving, but this structure produces the strongest adaptive report.

```json
{
  "case": {
    "title": "case title",
    "source_platform": "douyin / tiktok / youtube / unknown",
    "original_duration": 113.49,
    "effective_shot_count": 17,
    "asr_status": "asr + hard subtitles reviewed",
    "outputs": ["linked html pages", "1-3 markdown files", "director storyboard xlsx", "shot clips", "prompt pack"],
    "one_sentence": "what the video is really about",
    "core_reusable_value": "why this reference is reusable for production"
  },
  "content_profile": {
    "content_type": "vlog / tutorial / product / travel / food / game / interview / documentary / ad / screen recording / other",
    "story_mode": "event chain / instruction sequence / feature reveal / performance / conversation / montage / transformation",
    "production_goal": "remake / style reference / prompt pack / editing study / storyboard extraction",
    "target_platform": "douyin / tiktok / reels / youtube shorts / unknown",
    "mood_keywords": ["warm", "fast", "premium"],
    "audience_takeaway": "what the viewer should feel or learn"
  },
  "report_theme": {
    "name": "auto / editorial / warm / cool / dark / tech / documentary / nature / luxury / cute / minimal",
    "rationale": "why this report theme matches the video"
  },
  "rebuild_judgment": {
    "decision": "why this segmentation is chosen",
    "old_problem": "what automatic or previous split missed, if any",
    "tags": ["real life vlog", "warm family loop"]
  },
  "story_chain": [
    "opening motivation",
    "journey friction",
    "home task",
    "payoff",
    "quiet ending"
  ],
  "stages": [
    {
      "name": "stage name",
      "start": 0.0,
      "end": 35.5,
      "events": "main events",
      "function": "story / instruction / product function"
    }
  ],
  "style_layer": {
    "visual_style": "overall video style",
    "color_light": "color and lighting",
    "camera_language": "camera distance, motion, viewpoint, UI framing, or lens feeling",
    "editing_rhythm": "pace and rhythm",
    "sound_subtitle": "sound, voiceover, music, subtitle style",
    "reusable_prompt_block": "style prompt block to reuse"
  },
  "production_strategy": {
    "remake_angle": "how to remake or use this reference",
    "must_preserve": ["key story or visual elements"],
    "can_compress": ["parts that can be shortened"],
    "risks": ["what may fail in ai generation or editing"]
  },
  "asr_summary": {
    "note": "how asr/subtitles were used",
    "rows": [
      {
        "id": "01",
        "time": "0.00-7.10s",
        "text": "asr or subtitle line",
        "visual_cue": "matching visual clue"
      }
    ]
  },
  "shots": [
    {
      "id": 1,
      "title": "story-function title",
      "start": 0.0,
      "end": 7.1,
      "suggested_duration": "3-4s",
      "priority": "must_keep",
      "subtitle": "spoken line or empty",
      "visual": "what is visible",
      "action_emotion": "movement and feeling",
      "function_bridge": "story role and next connection",
      "asset_ref": "image 1",
      "evidence": "frame/time/subtitle evidence used for this judgment",
      "sound_design": "sound or ambience suggestion",
      "transition": "cut, match cut, zoom, swipe, UI transition, etc.",
      "negative_prompt": "what to avoid in generation",
      "generation_notes": "model-specific risk or production note",
      "beat": "optional: what this beat must accomplish",
      "shot_type": "optional: close-up / wide / screen recording / product macro / handheld etc.",
      "shot_size": "optional: ECU / CU / MCU / MS / WS etc.",
      "framing": "optional: centered / over-shoulder / top-down / symmetrical etc.",
      "camera_angle": "optional: eye-level / low-angle / high-angle etc.",
      "camera_movement": "optional: static / handheld push / pan / tilt / track etc.",
      "lens": "optional: wide / normal / tele / macro or focal-length feel",
      "scene": "optional: location or set name",
      "subject": "optional: person/product/pet/ui element",
      "blocking": "optional: movement path or stage direction",
      "composition": "optional: foreground-midground-background or layer note",
      "lighting": "optional: practical light / window backlight / soft key etc.",
      "remake_notes": "optional: human editing or remake instruction",
      "status": "optional: To do / In progress / Needs review / Approved / Retake / Done",
      "owner": "optional: producer/editor/model operator",
      "reviewer_notes": "optional: revision notes",
      "single_shot_prompt": "image-to-video prompt for this shot"
    }
  ],
  "assets": [
    {
      "id": 1,
      "title": "asset title",
      "path": "relative/or/absolute/path.jpg",
      "shot_id": 1,
      "role": "what this image contributes"
    }
  ],
  "seconds_scripts": {
    "complete_45_55": [
      {"time": "0-4s", "content": "what happens"}
    ],
    "compressed_24_30": [
      {"time": "0-3s", "content": "what happens"}
    ],
    "custom_versions": [
      {"name": "15 second hook version", "rows": [{"time": "0-2s", "content": "hook"}]}
    ]
  },
  "full_submission_prompt": "full prompt using all mapped images",
  "compressed_6_frame_prompt": "short prompt using six functional frames",
  "custom_sections": [
    {"title": "optional adaptive section", "body": "extra analysis for this video type"}
  ],
  "path_notes": [
    {"label": "source video", "path": "..."}
  ]
}
```

## Timing rules

- `start` and `end` are numbers in seconds.
- Shots should be sorted by `start`.
- Shots should not overlap unless there is an intentional repeated-use segment; explain repeated use in the title or function.
- Keep final shots as story, instruction, feature, or emotional beats. Merge tiny technical cuts when they serve the same function.

## Priority values

Use these exact values where possible:

- `must_keep`: required for story logic, instruction correctness, feature proof, or emotional payoff.
- `recommended`: useful and should usually stay.
- `optional`: can be cut in compressed versions.

## Theme names

`auto`, `editorial`, `warm`, `cool`, `dark`, `tech`, `documentary`, `nature`, `luxury`, `cute`, `minimal`.

## Missing data conventions

- Unknown exact speech: use `"subtitle": ""` and explain in `asr_summary.note`.
- Inferred line: prefix with `approx:`.
- No transcript: say `asr unavailable; visual decomposition only`.
- Unreadable visible subtitles: say hard subtitles appear present but are not reliably legible from sampled frames.


## Required output artifacts

The final render step should produce these files in `02-report/`:

- `case-report.html`: complete adaptive HTML case page.
- `00-overview.html`
- `01-style-strategy.html`
- `02-shot-breakdown.html`
- `03-director-storyboard.html`
- `04-prompts-and-paths.html`
- 1-3 Markdown files. Default split:
  - `01-case-analysis.md`
  - `02-shot-storyboard.md`
  - `03-prompt-pack.md`
- `storyboard-script.xlsx`: director-level Excel storyboard workbook for remake and modification.
- `full-submission-prompt.txt`
- `compressed-6-frame-prompt.txt`
- `case-manifest.json`

## Standard Excel storyboard columns

The workbook's main `02_Storyboard` sheet should preserve these director-facing columns:

1. Shot ID
2. Stage
3. Source Start (s)
4. Source End (s)
5. Source Duration (s) as formula
6. Remake Duration
7. Priority
8. Beat / Intent
9. Shot Type
10. Shot Size / Framing
11. Camera Angle
12. Camera Movement
13. Lens / FOV
14. Scene / Location
15. Subject / Role / UI
16. Blocking / Motion
17. Visual Content
18. Action / Emotion / Info Change
19. Composition / Layering
20. Lighting / Color
21. Dialogue / Subtitle / VO
22. Sound Design
23. Transition / Bridge
24. Function / Continuity
25. Asset Ref
26. Asset Path / Thumbnail
27. Evidence
28. Single-shot AI Video Prompt
29. Negative Constraints
30. Generation Notes
31. Remake / Edit Notes
32. Status
33. Owner
34. Reviewer Notes
