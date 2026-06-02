# Operating model

## System shape
Build the product as one master skill plus one runtime service.

- **master skill**: handles planning, packaging, continuity rules, provider routing, and human-facing outputs.
- **runtime service**: handles queueing, provider calls, storage, retries, browser automation, and status updates.

## Logical layers

1. **planning layer**
   - normalize briefs
   - generate screenplay package
   - derive shot list
2. **compilation layer**
   - compile storyboard image prompts
   - compile video director prompts
   - route providers
3. **execution layer**
   - submit provider tasks
   - poll task state
   - persist outputs
4. **review layer**
   - allow scene-level or shot-level reruns
   - preserve stable ids and references

## State machine

Use these stage states:
- `planned`
- `running`
- `completed`
- `pending_approval`
- `approved`
- `rejected`

Use these execution states for task batches:
- `not_started`
- `completed`
- `queued`
- `partial`
- `failed`

## Rerun rules

- **script change**: rebuild downstream artifacts for affected scenes and shots
- **style change**: rebuild image tasks and video tasks, but keep script ids stable
- **single shot failure**: rerun that shot only in the runtime layer; do not rebuild the full project unless continuity changed
- **provider outage**: switch to fallback provider if allowed by the project brief

## Provider strategy

Default provider labels:
- image: `seedance-image`
- image fallback: `z-image`, `midjourney`
- video: `seedance-video`

Keep provider labels stable in data contracts even when the concrete endpoint or automation backend changes.

## Runtime boundaries

The runtime should own these responsibilities:
- sqlite or database persistence
- worker queues
- provider adapter execution
- browser automation for jimeng where api access is unavailable
- file storage and asset indexing
- streaming or poll-based status updates

The skill should own these responsibilities:
- structured planning
- prompt compilation
- continuity logic
- rerun scoping
- approval gate decisions
- output packaging for humans and machines

## Review and editorial boundary

Planning should end at structured execution packages. Execution produces media outputs. Review decides whether outputs are kept, retried, or routed to manual qa. Editorial assembly consumes only completed or review-approved video tasks.
