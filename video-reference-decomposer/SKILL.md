---
name: video-reference-decomposer
description: decompose any user-provided video into an adaptive ai video production case package. use when the user provides a video, video folder, or reference clip and asks for shot breakdown, storyboard reverse engineering, subtitle/asr review, keyframe mapping, style analysis, ai video prompts, image-to-video prompt packs, compressed scripts, html/md case reports, or reusable production assets for tools such as jimeng, kling, runway, pika, veo, sora-style workflows, or generic video generation.
---

# Video Reference Decomposer

## Core promise

Turn any reference video into a production-ready case package: project folders, metadata, adaptive contact sheets, candidate segments, final narrative shot analysis, subtitle/asr summary when available, reusable style prompt blocks, per-shot AI-video prompts, compressed scripts, full multi-image prompts, 1-3 Markdown files, a linked multi-page HTML decomposition set, and a director-level Excel storyboard workbook for remake planning and modification.

The output must adapt to the video. Do not assume a warm vlog layout, 17 shots, family narrative, pet subject, or Douyin source. The report theme, shot count, story model, prompt style, and section emphasis should follow the actual input video.

Use the user's language for all human-facing analysis. If the user writes in Chinese, produce Chinese section titles and prose.

## Required workflow

Always run the helper scripts for video preparation and final rendering when a video file is available. Do not answer from memory only.

1. Create a project folder.
2. Run `scripts/prepare_case.py` on the source video.
3. Inspect the generated `_work/case_seed.json`, contact sheets, frame index, scene-candidate list, transcript/SRT files if available, and any user context.
4. Decide the final effective shots by narrative, instructional, emotional, visual, or functional beats. Do not use mechanical scene cuts as the final answer.
5. Create `analysis.json` from real multimodal evidence using the prepared frames, contact sheets, timings, and subtitles. Keep the shot count adaptive.
6. Run `scripts/validate_analysis.py`. In final semantic mode, placeholder-style copy must fail validation.
7. Run `scripts/split_video.py` to cut final shot clips and thumbnails.
8. Run `scripts/render_case.py` to produce the linked HTML sequence, the full HTML report, 1-3 Markdown files, prompt files, a director-level Excel storyboard workbook, and `case-manifest.json`.
9. Return the report paths and a short summary of what was produced.

## One-command adaptive starter

When the user wants to start from any video and get a complete first-pass package immediately, use this wrapper. It runs preparation, creates an adaptive draft analysis, turns that draft into a semantically grounded final `analysis.json`, validates it, cuts shot clips, and renders the HTML sequence, Markdown files, and Excel workbook.

```bash
python scripts/generate_case.py \
  --video INPUT_VIDEO \
  --out PROJECT_DIR \
  --title "case title" \
  --source-platform "source platform or unknown" \
  --language auto \
  --theme auto
```

This default path requires multimodal API configuration:

```bash
set OPENAI_API_KEY=YOUR_KEY
set OPENAI_MODEL=gpt-4.1-mini
set OPENAI_BASE_URL=https://api.openai.com/v1
```

If `OPENAI_BASE_URL` already includes `/v1`, keep it as-is.

## Preparation command

```bash
python scripts/prepare_case.py \
  --video INPUT_VIDEO \
  --out PROJECT_DIR \
  --title "case title" \
  --source-platform "source platform or unknown"
```

Optional inputs:

```bash
--sample-count 0             # 0 means auto based on duration
--srt PATH_TO_SRT
--transcript PATH_TO_TRANSCRIPT_MD_OR_TXT
--asr none|whisper
--scene-threshold 0.32
--copy-mode copy|symlink
--theme auto|editorial|warm|cool|dark|tech|documentary|nature|luxury|cute|minimal
--language auto|zh|en
--skip-clips
--skip-excel
--md-mode one|three
```

Use `--asr whisper` only if a local whisper command or package is already installed. Do not download models unless the user explicitly asks.

## Fast skeleton fallback

If the user needs a quick structural shell before full reasoning, run:

```bash
python scripts/draft_analysis.py \
  --project PROJECT_DIR \
  --out PROJECT_DIR/_work/analysis_draft_auto.json \
  --language auto \
  --theme auto
```

This generates a renderable draft, not the final expert analysis. Use it only as a starting point. For final work, inspect the frames and rewrite `analysis.json` with real visual and narrative observations.

If the user explicitly wants to bypass semantic analysis and render the scaffold anyway, use:

```bash
python scripts/generate_case.py \
  --video INPUT_VIDEO \
  --out PROJECT_DIR \
  --accept-draft-as-final
```

This is a fallback path only. It intentionally produces template-like scaffold content and should not be presented as a content-grounded final analysis.

## Adaptive analysis rules

- First classify the video type: vlog, tutorial, product demo, ad, interview, lecture, screen recording, gameplay, food/cooking, travel, performance/music/dance, sports/action, pet/animal, documentary, cinematic narrative, news/explainer, or other.
- Choose the story model to match the type:
  - vlog/travel: route, encounter, task, payoff, ending.
  - tutorial/screen recording: problem, setup, operation, result, caution.
  - product/ad: hook, pain point, feature proof, benefit, CTA.
  - interview/lecture: topic setup, key points, examples, conclusion.
  - performance/music/dance: intro, phrase changes, highlight moves, climax, outro.
  - gameplay/sports/action: setup, escalation, key event, reaction, outcome.
  - documentary/news: context, evidence, development, implication, resolution.
- Let final shot count emerge from the actual video. A 20-second clip may only need 5-8 shots; a 2-minute dense vlog may need 14-24; a long lecture may need chapters plus representative shots.
- A final shot is a production beat, not necessarily a camera cut. Merge tiny technical cuts when they serve one beat; split long continuous clips when the function changes.
- Use visual frames, transcript/asr, visible subtitles, audio cues, user context, and platform conventions together.
- If ASR is missing, still complete a visual decomposition, but label spoken lines as unavailable or inferred. Do not invent exact dialogue.
- If visible subtitles are readable in frames, treat them as hard-subtitle evidence and mention visual checking.
- Mark each shot as `must_keep`, `recommended`, or `optional` according to its production function.
- Give each shot a suggested compressed duration that fits the chosen remake target, not a fixed 45-55 second target.
- Produce actionable AI-video generation prompts, not only descriptive criticism.

## Adaptive HTML report requirements

The renderer supports adaptive themes and dynamic content. In `analysis.json`, set:

- `report_theme.name`: `auto`, `editorial`, `warm`, `cool`, `dark`, `tech`, `documentary`, `nature`, `luxury`, `cute`, or `minimal`.
- `report_theme.rationale`: why this visual theme matches the source video.
- `content_profile.content_type`: the dominant source-video type.
- `content_profile.production_goal`: what the reference can be reused to produce.
- `production_strategy`: what must be preserved, what can be compressed, and what may fail during AI generation.

Build a complete output package with adaptive HTML, 1-3 Markdown files, and a director-level Excel storyboard workbook. Adapt labels and density to the actual video. The HTML output should be a linked sequence of dense `.html` pages plus a full one-file report; the Markdown files should be focused production documents; the Excel file should be editable for remake tracking.

1. Hero summary with duration, effective shot count, subtitle/ASR status, adaptive theme, output assets, and core reusable value.
2. Original video theater and, when available, frame contact sheet.
3. Adaptive decomposition judgment explaining why the final segmentation was chosen.
4. Story/chapter/logic structure map.
5. Style layer: visual style, color/light, camera language, editing rhythm, sound/subtitle, authenticity/production constraints, reusable style prompt block.
6. ASR/subtitle track synopsis when available.
7. Rolling shot theater: one card per effective shot, with clip/thumbnail, subtitle, visual content, action/emotion, function/bridge, evidence, sound/transition notes, negative constraints, and AI-video prompt when relevant.
8. Director storyboard matrix page: a dense horizontal HTML table with timing, beat, camera syntax, staging, evidence, prompt, and notes.
9. Asset mapping table/grid using numbered images or frames.
10. Seconds-script versions. Adapt the variants to the video; renderer supports `complete_45_55`, `compressed_24_30`, and `custom_versions`.
11. Full multi-image submission prompt and compressed functional-frame prompt.
12. Production strategy: what to keep, what can be compressed, risks, and generation notes.
13. Local asset path notes.

## Markdown output requirements

Write 1-3 Markdown files, never a large pile of fragments. Default to three focused files:

1. `01-case-analysis.md`: case overview, content profile, decomposition judgment, structure, style layer, ASR/subtitle notes, production strategy, and paths.
2. `02-shot-storyboard.md`: shot-by-shot production script with source time, remake duration, priority, visual content, action/emotion, function/bridge, asset reference, and single-shot prompts.
3. `03-prompt-pack.md`: reusable style prompt, seconds-script versions, full submission prompt, compressed functional-frame prompt, and all single-shot prompts.

Use `--md-mode one` only when the user explicitly wants one consolidated Markdown file.

## Standard Excel storyboard requirements

Always create `02-report/storyboard-script.xlsx` unless the user explicitly asks to skip spreadsheets. This workbook is the producer-facing, director-level remake and modification sheet. It must include:

- `01_Overview`: case metadata, content type, remake goal, risks, output file paths.
- `02_Storyboard`: the main director storyboard table with source start/end, source duration formula, remake duration, priority, beat/intent, shot type, shot size/framing, camera angle, camera movement, lens/FOV, scene/location, subject/UI, blocking/motion, visual content, action/emotion, composition/layering, lighting/color, dialogue/subtitle/VO, sound, transition, function/continuity, asset ref/path, evidence, single-shot AI prompt, negative constraints, generation notes, remake/edit notes, status, owner, reviewer notes.
- `03_Scripts`: seconds-script variants.
- `04_Prompt_Pack`: style prompt, full prompt, compressed prompt, and single-shot prompts.
- `05_Assets`: asset mapping and upload order.
- `06_Remake_Checklist`: preserve/compress/risk checklist for production review.

Format the workbook with frozen headers, filters, wrapped text, sensible column widths, dropdowns for priority/status, and editable columns for owners, status, remake notes, and reviewer notes.

## Shot card writing standard

For every shot, include:

- `title`: a short function-oriented title.
- `start` and `end`: exact seconds from the source video.
- `suggested_duration`: compressed remake duration.
- `priority`: `must_keep`, `recommended`, or `optional`.
- `subtitle`: exact or approximate speech/subtitle if available.
- `visual`: concrete objects, setting, character position, screen state, or camera angle.
- `action_emotion`: what changes and what feeling or user value it creates.
- `function_bridge`: why this shot exists and how it connects to the next shot.
- `asset_ref`: mapped image/frame reference such as `image 3`.
- `single_shot_prompt`: grounded prompt for image-to-video or text-to-video generation.
- Optional but useful: `evidence`, `sound_design`, `subtitle_design`, `transition`, `negative_prompt`, `generation_notes`, `shot_type`, `shot_size`, `framing`, `camera_angle`, `camera_movement`, `lens`, `focal_length`, `scene`, `location`, `subject`, `ui_state`, `blocking`, `subject_motion`, `composition`, `layering`, `lighting`, `color`, `remake_notes`, `status`, `owner`, `reviewer_notes`.

## Prompt writing standard

Prompts should be grounded, production-friendly, and reusable:

- Mention the reference image/frame number when applicable.
- Describe camera distance, viewpoint, motion, lighting, environment, subject behavior, and pacing.
- Preserve the original video's style layer.
- Use platform-neutral wording by default; add Jimeng/Kling/Runway/etc. variants only if useful.
- Avoid over-polished cinematic language unless the reference actually has that look.
- Include subtitle style and sound atmosphere only where relevant.
- Maintain character, product, UI, environment, and wardrobe consistency across shots.
- Add negative constraints when generation models may drift: no character redesign, no random background change, no fake extra objects, no ad-like polish unless desired.

## Long-video handling

For videos longer than about 3 minutes, first create a coarse chapter map from sampled frames and transcript. Then either decompose the whole video at chapter level with representative shots, or focus the full shot theater on the most production-relevant chapter. If the user explicitly asks for the full video, proceed in batches and keep one final consolidated report.

## Final response

After rendering, tell the user:

- where the linked HTML sequence entry page and the full HTML report are.
- where the 1-3 Markdown files are.
- where the Excel storyboard workbook is.
- where shot clips, thumbnails, and keyframes are.
- the final shot count, video type, and whether ASR/subtitles were available.
- any limitations, such as missing ASR, unreadable subtitles, no audio track, or missing ffmpeg.
