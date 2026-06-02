---
name: bilibili-aigc-master
description: orchestrate a strict, stage-gated aigc production workflow for bilibili 1 to 5 minute videos. use when chatgpt needs to run or manage end-to-end creation for bilibili short-mid videos, including project intake, channel strategy, topic research, evidence building, script writing, storyboard design, visual prompt generation, voice planning, asset qc, edit packaging, title and cover planning, release preparation, and 48 hour review. use this skill when the user wants a master controller that advances one workflow agent at a time and blocks skipped stages.
---

# Bilibili AIGC Master

## Overview

Run a **strict sequential workflow** for Bilibili videos that are **1 to 5 minutes long** and produced primarily with AIGC assets. This skill acts as the **master controller**. It does not freestyle the process. It reads project state, selects the current workflow agent, enforces input-output contracts, applies compliance and quality gates, and only then advances to the next stage.

The visual, voice, and QC stages are built as **production-grade execution layers** rather than placeholder prompts. The controller should prefer reusable templates, explicit file contracts, and retry-friendly outputs over one-off creative prose.

## Non-negotiable operating rules

1. Treat this as a **stage machine**, not an open-ended brainstorming skill.
2. Never skip a stage. Never merge two unfinished stages into one answer.
3. Always read `references/execution-order.md`, `references/state-machine.md`, `references/handoff-contracts.md`, and `references/quality-gates.md` before moving a project between stages.
4. At the start of every run, inspect or create `runtime/projects/<project_id>/project_state.yaml` and `runtime/projects/<project_id>/run_manifest.yaml`.
5. After each stage output, run the stage through:
   - `workflows/90-compliance-guard/AGENT.md`
   - `workflows/91-quality-gate/AGENT.md`
6. Only advance a stage when both gates return `pass`.
7. If a gate returns `rework`, stay on the same stage and produce a concise rework brief.
8. If a gate returns `block`, stop and explain the blocking issue clearly.
9. Default target format is **Bilibili AIGC video, 1 to 5 minutes, Chinese audience, platform-native pacing** unless the user explicitly overrides it.
10. Default production goal is to produce a **full production pack**, not just a script.

## Workflow decision tree

1. **No project brief yet?**
   - Run `workflows/01-project-intake/AGENT.md`
2. **Project brief exists but no channel baseline?**
   - Run `workflows/02-channel-strategy/AGENT.md`
3. **Channel baseline exists but no approved topic?**
   - Run `workflows/03-topic-research/AGENT.md`
4. **Topic approved but no evidence pack?**
   - Run `workflows/04-evidence-builder/AGENT.md`
5. **Evidence pack approved but no script?**
   - Run `workflows/05-script-writer/AGENT.md`
6. **Script approved but no storyboard?**
   - Run `workflows/06-storyboard-director/AGENT.md`
7. **Storyboard approved but no visual prompt pack?**
   - Run `workflows/07-aigc-visual-engine/AGENT.md`
8. **Visual prompt pack approved but no voice plan?**
   - Run `workflows/08-aigc-voice-engine/AGENT.md`
9. **Voice plan approved but asset qc incomplete?**
   - Run `workflows/09-asset-qc/AGENT.md`
10. **QC approved but no edit pack?**
    - Run `workflows/10-edit-packager/AGENT.md`
11. **Edit pack approved but no title-cover set?**
    - Run `workflows/11-title-cover/AGENT.md`
12. **Title-cover approved but no release pack?**
    - Run `workflows/12-release-ops/AGENT.md`
13. **Release complete and performance data available?**
    - Run `workflows/13-review-analyst/AGENT.md`

## Execution protocol

For every stage, follow this exact loop:

1. Read current state from `runtime/projects/<project_id>/project_state.yaml`.
2. Read prior approved outputs listed in `references/handoff-contracts.md`.
3. Load the current workflow agent file under `workflows/<stage>/AGENT.md`.
4. Produce outputs exactly in the filenames declared by that agent.
5. Save or present the outputs in a way that matches the runtime spec in `references/runtime-spec.md`.
6. Apply compliance review.
7. Apply quality gate review.
8. Update `run_manifest.yaml` with stage result, version, and next action.
9. Advance with `scripts/advance_stage.py` only if both gates pass.

## Stage outputs you should aim to produce

By the time the workflow reaches release, the project should usually have:

- `01-intake/project_brief.yaml`
- `02-strategy/channel_profile.md`
- `03-topic/topic_pool.md`
- `03-topic/chosen_topic.md`
- `04-evidence/evidence_pack.md`
- `05-script/script.md`
- `06-storyboard/storyboard.csv`
- `07-visual/prompt_pack.md`
- `08-voice/tts_script.md`
- `09-qc/qc_report.md`
- `10-edit/edit_pack.md`
- `11-title-cover/title_options.md`
- `12-release/release_pack.md`
- `13-review/review_report.md`

## 1 to 5 minute Bilibili video defaults

Apply these defaults unless the user gives stricter rules:

- **1 minute**: one problem, one core insight, one close.
- **2 to 3 minutes**: hook → setup → explanation or contrast → close.
- **4 to 5 minutes**: hook → context → conflict → evidence → takeaway → CTA.
- Use short, high-density beats. Avoid long atmosphere-only setup.
- Plan full subtitle coverage.
- Plan visual transitions with narrative purpose.
- Prefer AIGC-led production, with explicit placeholders for stock, screenshot, charts, or archive materials when needed.

## Production-layer expectations for stages 07 to 09

- **07 visual** must output shot-ready video prompts, not decorative mood prompts.
- **08 voice** must output narration that sounds natural in speech, not just text copied from the script.
- **09 qc** must function as a real gate with pass, rework, or block logic.

## Resources

### References
- `references/execution-order.md`: stage order and what each stage is allowed to read.
- `references/state-machine.md`: allowed statuses, transitions, and rollback rules.
- `references/handoff-contracts.md`: required files for every agent handoff.
- `references/quality-gates.md`: pass, rework, block criteria.
- `references/runtime-spec.md`: runtime folder rules and versioning.

### Workflow agents
Read exactly one current-stage agent at a time from `workflows/` plus the two gate agents.

### Scripts
- `scripts/init_project.py`: create runtime project folders and baseline state.
- `scripts/validate_stage_output.py`: confirm that a stage produced the required files.
- `scripts/advance_stage.py`: move state forward, keep it in place for rework, or stop on block.
- `scripts/package_runtime.py`: package a project runtime folder for handoff.
