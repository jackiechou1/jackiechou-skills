# Adaptive Analysis Playbook

Use this playbook after `prepare_case.py` and `draft_analysis.py` have produced the project scaffold.

## 1. Read evidence in this order

1. `case_seed.json`: duration, source video, optional SRT/transcript, generated assets.
2. `01-analysis/contact-sheets/frame-contact-sheet.jpg`: quick visual overview.
3. `01-analysis/frame-index.csv`: exact frame timestamps and paths.
4. `01-analysis/scene-cuts.csv`: automatic visual change candidates.
5. `01-analysis/segments-draft.json`: initial time blocks.
6. `04-asr/*`: SRT, transcript, audio/whisper outputs if present.
7. User instructions: target platform, preferred duration, remake goal, language.

## 2. Choose the decomposition type

| Video type | Best shot logic | Prompt emphasis | Report theme hints |
|---|---|---|---|
| Vlog / daily life | narrative beats and emotional turns | handheld realism, location continuity, natural sound | warm, cute, editorial |
| Tutorial / education | instruction steps | readability, step sequence, captions, hand/cursor actions | minimal, tech, editorial |
| Product / ad | feature reveals and proof points | material, macro detail, lighting, benefit logic | luxury, tech, minimal |
| Food | prep steps and sensory payoff | texture, steam, hand movement, kitchen sound | warm, documentary, luxury |
| Travel | route, landmark, transition, experience | environment, movement, weather, crowd, POV | cool, nature, editorial |
| Game / screen recording | UI/menu/combat/problem-solving phases | interface continuity, readable UI, action timing | dark, tech |
| Interview / documentary | question, answer, evidence insert, reaction | framing, authenticity, subtitle accuracy | documentary, minimal |
| Sports / performance | setup, attempt, peak, result, reaction | speed, body motion, crowd/ambient sound | dark, editorial, cool |
| Music / dance | intro, phrase changes, peak moves, ending pose | rhythm, camera motion, stage light | dark, luxury, editorial |
| Animation / meme | gag setup, escalation, punchline | character consistency, timing, caption rhythm | cute, dark, editorial |

## 3. Derive adaptive shot count

Start from automatic segments, then correct by function:

- Merge: same location + same purpose + no new information.
- Split: new location, new task, new speaker, new product feature, new UI state, emotional turn, or payoff.
- Keep: establishing shots, context, transformation steps, proof frames, payoff, and ending.
- Drop or mark optional: repeated b-roll, dead air, duplicated gestures, unreadable transitions.

Recommended bounds:

- Under 20s: 4-8 shots.
- 20-60s: 6-14 shots.
- 60-180s: 10-28 shots.
- 3-8 minutes: chapter map + 18-40 key shots.
- Over 8 minutes: chapter-first. Break into batches if full detail is required.

## 4. Write adaptive sections

The HTML renderer can display optional fields if present. Add them when useful:

```json
"content_profile": {
  "content_type": "tutorial",
  "story_mode": "instruction sequence",
  "production_goal": "remake as ai short video",
  "target_platform": "douyin",
  "mood_keywords": ["clean", "practical", "fast"],
  "audience_takeaway": "learn the workflow quickly"
}
```

```json
"report_theme": {
  "name": "tech",
  "rationale": "screen-heavy app workflow with clean UI and stepwise logic"
}
```

```json
"production_strategy": {
  "remake_angle": "compress tutorial into 30 seconds",
  "must_preserve": ["key UI states", "final result", "caption clarity"],
  "can_compress": ["waiting time", "repeated clicks"],
  "risks": ["small text must remain readable"]
}
```

```json
"custom_sections": [
  {"title": "Feature logic", "body": "Why the product reveal order works."},
  {"title": "Editing opportunities", "body": "Where to speed ramp or add captions."}
]
```

## 5. Generate prompts by content type

### Vlog / daily life
Mention handheld or action-camera feeling, imperfect framing, ambient sound, natural lighting changes, continuity of subject and place.

### Tutorial / screen recording
Mention readable screen, exact UI state, cursor/tap behavior, step label captions, clean zooms, no fictional UI changes.

### Product / ad
Mention feature reveal, macro detail, material, surface texture, lighting quality, brand-neutral premium look, benefit proof.

### Documentary / interview
Mention authentic framing, natural pauses, location sound, subtitle accuracy, reaction inserts, evidence b-roll.

### Performance / sport / dance
Mention rhythm, body movement, timing, camera tracking, crowd/noise if visible, climax and result.

## 6. Missing-data rules

- No transcript: use visual-only analysis and say exact dialogue is unavailable.
- Unreadable subtitles: note that hard subtitles are present but not reliably readable.
- Silent video: focus on visual rhythm and implied sound design.
- Screen recording with tiny UI: include a readability warning.
- Very blurry footage: analyze structure and motion, but avoid over-specific visual claims.
