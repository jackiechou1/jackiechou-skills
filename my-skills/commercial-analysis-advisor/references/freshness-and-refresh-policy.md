# Freshness and Refresh Policy

Use this file to decide whether a reusable analysis artifact can be trusted as-is, needs a light update, needs a full refresh, or should be treated as stale.

## Principle

A reusable asset is only valuable if its freshness is legible. Do not treat every saved card, matrix, summary, or thesis as equally current. Every reusable artifact should carry both a freshness view and a next action.

## 1. Four freshness states

Classify durable artifacts into one of four states:
- `current` -> safe to reuse for active work
- `watch` -> still usable, but there is a near-term risk of drift
- `refresh soon` -> update before any consequential decision or reuse
- `stale` -> do not rely on without a meaningful refresh

## 2. Five update actions

When reviewing an old artifact, pick one action:
- `reuse` -> no meaningful changes needed
- `append` -> add evidence while keeping the original frame intact
- `refresh` -> revise parts of the artifact because new evidence changed the view
- `supersede` -> create a new version because the business, market, or decision context changed materially
- `archive` -> preserve for history but stop using operationally

## 3. Default priority logic

### High refresh priority
Use `high` priority when:
- the artifact is tied to an active investment, partnership, acquisition, or board-level decision
- the company or sector is fast-moving
- the artifact contains pricing, traction, margin, regulatory, product, or competitive assumptions likely to move quickly
- a new external event could change the conclusion

### Medium refresh priority
Use `medium` priority when:
- the artifact remains strategically relevant but is not tied to an immediate decision
- recent data would improve accuracy but would not necessarily overturn the core view

### Low refresh priority
Use `low` priority when:
- the artifact is structural, historical, or reference-oriented
- the subject changes slowly and the conclusion is not currently decision-critical

## 4. Asset-specific heuristics

### Company card
Refresh sooner when growth, monetization, funding, product strategy, or management changed.

### Competitor card
Refresh sooner when pricing, channel strategy, distribution scale, product releases, or category positioning changed.

### Competitor matrix
Refresh sooner when the comparison is being used for an active choice or when one of the comparison dimensions changed materially.

### Industry card
Refresh less often unless there is a major regulatory, technological, or structure shift.

### Thesis card
Refresh whenever disconfirming signals appear or when new evidence directly touches the thesis assumptions.

### Risk register
Refresh on a fixed cadence for active decisions and immediately when a trigger condition is hit.

### Decision log
Do not refresh routinely. Reopen only if new evidence could change the decision.

## 5. Trigger-based refresh rules

Escalate to `watch` or `refresh soon` when any of the following happen:
- new funding round, M&A, partnership, or major customer win/loss
- pricing reset or major monetization change
- material product launch or platform-model shift
- regulatory or policy change affecting demand, supply, or margin
- management turnover or strategic reorganization
- sudden operating stress such as retention decline, margin compression, or supply disruption

## 6. Review windows

Use these as defaults, not hard rules:
- active company card -> 30 to 60 days
- active competitor card -> 30 to 60 days
- competitor matrix used in a live decision -> 30 days
- industry card in a stable market -> 90 to 180 days
- thesis card -> on trigger or 30 to 90 days
- risk register -> at each decision checkpoint or monthly when live
- one-page summary -> aligned to the source artifact it summarizes

## 7. What to say when you refresh

When updating a reusable artifact, always make the delta legible:
- what changed
- what remained stable
- which evidence caused the update
- whether confidence went up, down, or stayed the same
- when the artifact should next be reviewed

## 8. What to do when evidence is mixed

If old evidence is strong and new evidence is weaker, do not overwrite silently. Keep the old conclusion visible, mark the artifact as `watch`, and describe what would resolve the conflict.

## 9. Recommended answer behavior

When the user asks for an updated view:
1. state whether you are reusing, appending, refreshing, superseding, or archiving the old artifact
2. show the refreshed artifact or the changed fields
3. add a compact refresh note
4. update the link block if the artifact’s relationships changed

## 10. Interaction with version policy

Use freshness and versioning together:
- if freshness changes but the conclusion does not, prefer a same-version update
- if new evidence changes the conclusion, scope, or decision frame, create a new version
- if the old artifact is no longer safe operationally, keep it for history but remove it from the latest view

See `references/version-management-policy.md` for major vs minor version rules.

## 11. Compact refresh note

Use this format when useful:

```yaml
refresh_note:
  action: "refresh"
  freshness_status: "watch"
  refresh_priority: "high"
  what_changed: []
  what_did_not_change: []
  confidence_delta: "up|flat|down"
  next_review_date: "YYYY-MM-DD"
```
