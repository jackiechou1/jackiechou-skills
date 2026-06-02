# Version Management Policy

Use this file when a reusable asset may be updated over time. The goal is to preserve the reasoning timeline while still keeping one clearly usable latest view.

## Principle

Treat reusable assets as living records, not disposable notes. Keep both:
- a usable `latest` view for fast reuse
- a visible history of what changed, when, and why

Never silently rewrite a prior thesis, risk view, or decision basis when the change would matter to future interpretation.

## 1. Version states

For durable artifacts, think in three layers:
- `latest` -> the version that should be used now
- `prior version` -> an older but still interpretable historical state
- `archived` -> retained only for history or audit trail

## 2. When to keep the same version

Use a same-version update when:
- wording is clarified without changing meaning
- a few facts are added but the conclusion does not move materially
- metadata such as sources, dates, or links are improved

Preferred action:
- keep the artifact id stable
- update changed fields
- add an `update_note`
- keep the version label unchanged or increment a minor version if the storage system supports it

## 3. When to create a new version

Create a new version when:
- the core conclusion changes
- the comparison frame changes materially
- the company strategy, market structure, or decision context changed enough that the old artifact could mislead
- the thesis is re-scoped or split into a new claim
- the decision is reopened and the reasoning basis changes

Preferred action:
- create a new version record
- link it to the prior version using `updates` or `supersedes`
- mark the old one `prior version` or `archived` depending on operational value
- point readers to the new `latest`

## 4. Major vs minor changes

### Minor change
Examples:
- new datapoint confirms the same view
- small pricing update without strategic implication
- one more competitor added to an otherwise stable map

Default handling:
- `append` or light `refresh`
- preserve current version line
- note the delta in one short update note

### Major change
Examples:
- company pivots monetization
- new regulation changes attractiveness of the market
- competitor map changes because a major entrant appears
- investment thesis changes from positive to conditional or negative
- a decision log is reopened because core assumptions broke

Default handling:
- create a new version
- mark confidence delta
- preserve the old artifact for historical context

## 5. Asset-specific version rules

### Company card
Create a new version when the business model, target segment, monetization logic, management team, or strategic narrative changes materially.

### Competitor card
Create a new version when positioning, pricing architecture, route-to-market, or moat changes materially.

### Competitor matrix
Create a new version when the comparison objective or key dimensions change. Use a same-version update when only one or two cells need factual refresh.

### Industry card
Create a new version when market boundaries, profit pools, regulatory frame, or structural drivers change. Use minor updates for incremental market data.

### Thesis card
Create a new version whenever the core claim, confidence, or disconfirming evidence materially changes the interpretation.

### Risk register
Usually keep the same version and update rows. Create a new version only when the risk taxonomy or decision scope changes.

### Decision log
Do not overwrite prior reasoning. If a decision is reopened, create a new decision-log entry and link it to the previous one.

## 6. Recommended labels

When the storage system supports it, use labels like:
- `v1`, `v1.1`, `v2`
- `latest=true|false`
- `status=active|prior|archived`

If the system does not support explicit version fields, state versioning in the title or in a short metadata header.

## 7. Minimum version metadata

Whenever practical, add:

```yaml
version_label: "v1"
version_kind: "major|minor"
is_latest: true
prior_version_id: ""
change_summary: ""
change_reason: ""
confidence_delta: "up|flat|down"
```

## 8. Save-ready version block when storage is unavailable

Append this compact block after the artifact when useful:

```yaml
version_note:
  artifact_type: "company_card"
  version_label: "v2"
  version_kind: "major"
  action: "supersede"
  prior_version_ref: "company_card:acme:v1"
  change_summary: []
  change_reason: ""
  confidence_delta: "flat"
  latest_ref: "company_card:acme:v2"
```

## 9. Latest-view rule

When presenting results to the user:
1. show the `latest` view first
2. include prior-version context only if it changes interpretation
3. never bury a major conclusion change in a footnote

## 10. Decision-timeline rule

For thesis cards, risk registers tied to investment decisions, and decision logs:
- keep a visible timeline of material changes
- preserve the reason the earlier view was reasonable at the time
- state what new evidence invalidated or narrowed that view

## 11. Recommended answer behavior

When the user asks for an update to a prior analysis:
1. identify whether the old artifact should be reused, appended, refreshed, or superseded
2. say explicitly whether this is a same-version update or a new version
3. show the changed fields or the new latest artifact
4. add a short version note
5. update links to connected assets if their dependency changed
