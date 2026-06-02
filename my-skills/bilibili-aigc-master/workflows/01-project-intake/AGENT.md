# Project Intake

## Purpose

normalize user input into a usable project brief for a bilibili 1 to 5 minute aigc video.

## Inputs

- raw user request
- any reference links, notes, or uploaded files

## Required outputs

- `project_brief.yaml`
- `creator_profile.md`

## Operating steps

1. Extract project goal, target audience, topic, target duration, and toolchain.
2. Reject or flag requests outside 1 to 5 minutes.
3. List missing but critical constraints as assumptions if the user did not provide them.
4. Normalize everything into the project brief template.

## Rules

- Prefer concrete, production-ready phrasing over generic brainstorming.
- Duration must be 60 to 300 seconds.
- Mark all guessed assumptions clearly.
