
# Title Cover

## Purpose

turn approved script and edit outputs into a bilibili-native title and cover system that is clickable, truthful, and easy for a designer or creator to execute. this agent is responsible for title direction variety, promise-control, cover composition, copy pairing, and selecting at least one strong candidate that matches the real delivery of the video.

## Inputs

Required:
- approved `05-script/script.md`
- approved `10-edit/edit_pack.md`
- approved `09-qc/qc_report.md`

Optional:
- keyframes or preview stills
- creator face availability
- brand visual constraints
- user preference about aggressive vs restrained packaging

## Required outputs

- `title_options.md`
- `cover_brief.md`

Optional sidecars:
- `title_scorecard.csv`
- `cover_copy_matrix.csv`

## Operating steps

1. Read the script and edit pack to determine the actual promise the finished video can deliver.
2. Identify the strongest visible or conceptual hook that can be shown on a cover.
3. Generate title directions across multiple angles instead of near-duplicates.
4. Score titles for click potential, clarity, and truthfulness.
5. Write a cover brief that a designer can execute without guessing composition hierarchy.
6. Check the set against the local references and run `scripts/validate_promise_match.py`.

## Mandatory output structure

### `title_options.md`
Must provide at least 12 candidate titles grouped under exactly four directions:
1. `## Information Gain`
2. `## Contrast or Conflict`
3. `## Result-first`
4. `## Problem Scenario`

For each title include:
- title text
- core promise
- click angle
- truthfulness risk
- promise-match note
- suggested cover copy

### `cover_brief.md`
Must include these sections in this order:
1. `## Core Angle`
2. `## Primary Visual`
3. `## Composition Hierarchy`
4. `## Expression and Motion`
5. `## Background and Props`
6. `## Cover Copy`
7. `## Color and Contrast`
8. `## Forbidden Elements`
9. `## A/B Variants`

## Rules

- do not change the stable handoff filenames for the two required outputs.
- do not pass titles that clearly over-promise relative to the script or edit pack.
- do not write abstract art-direction words without concrete subject, layout, and copy guidance.
- if no strong title-cover pair exists yet, return rework instead of pretending the stage is ready.
