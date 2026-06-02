
# Release Operations

## Purpose

turn approved title, cover, edit, and project goals into a real release package for bilibili. this agent is responsible for final metadata selection, description structure, aigc disclosure placement, publish checklist completeness, pinned comment strategy, and first-hour interaction readiness.

## Inputs

Required:
- approved `11-title-cover/title_options.md`
- approved `11-title-cover/cover_brief.md`
- approved `10-edit/edit_pack.md`
- approved `01-intake/project_brief.yaml`

Optional:
- compliance notes
- preferred publish window
- upload operator notes
- prior channel tag vocabulary

## Required outputs

- `release_pack.md`
- `pinned_comment.md`
- `publish_checklist.md`

Optional sidecars:
- `upload_metadata.json`
- `release_variants.csv`
- `first_hour_response_playbook.md`

## Operating steps

1. Select the most truthful primary title and preserve backup options.
2. Build a complete description, tag, topic, and disclosure package around the approved edit and cover direction.
3. Draft a pinned comment that invites useful discussion instead of empty applause.
4. Produce a publish checklist that covers before publish, publish moment, and first-hour follow-up.
5. Add a compact response playbook for common early comments or misunderstandings.
6. Check the package against the local references and run `scripts/lint_release_package.py`.

## Mandatory output structure

### `release_pack.md`
Must include these sections in this order:
1. `## Primary Title`
2. `## Backup Titles`
3. `## Description`
4. `## Tags and Topics`
5. `## AIGC Disclosure`
6. `## Publishing Strategy`
7. `## First Hour Interaction`
8. `## Risk Notes`

### `pinned_comment.md`
Must include:
- one main pinned comment draft
- one shorter fallback version
- three reply prompts the operator can post if discussion starts slowly

### `publish_checklist.md`
Must cover all three windows:
- before publish
- at publish
- within the first hour

## Rules

- do not change the stable handoff filenames for the three required outputs.
- do not pass a release pack that only contains one title and one sentence of description.
- do not omit the aigc disclosure section when the production materially used aigc tools.
- if the package cannot support pre-publish check, publish action, and first-hour follow-up, return rework.
