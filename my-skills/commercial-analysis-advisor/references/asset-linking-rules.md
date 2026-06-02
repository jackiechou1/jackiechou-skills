# Asset Linking Rules

Use this file when the skill needs to maintain relationships between reusable analysis assets. The goal is to make the knowledge base behave like a connected analysis system rather than a folder of unrelated notes.

## Principle

Every saved artifact should answer two questions:
1. what is this artifact about?
2. what other artifacts should be read with it?

When storage is available, attach links explicitly. When storage is unavailable, output a save-ready link block.

## 1. Core relationship types

Use these relationship labels consistently:
- `focuses_on` -> the primary company, market, product, category, or decision topic
- `compares_with` -> related competitors or comparable companies
- `supports` -> evidence or artifact that strengthens another artifact
- `summarizes` -> condensed version of a larger artifact
- `derived_from` -> created from a broader report or source pack
- `tests` -> hypothesis, thesis, or issue tree being evaluated
- `tracks_risk_for` -> risk register or risk item tied to a decision, company, or thesis
- `records_decision_for` -> decision log tied to a project, company, or market entry question
- `updates` -> newer version of an existing artifact
- `related_to` -> fallback relationship when the exact link is useful but does not fit the more specific labels above

## 2. Minimum linking rules by artifact type

### Company card
Should link to:
- the relevant industry card using `related_to` or `focuses_on`
- major competitor cards using `compares_with`
- any competitor matrix that includes the company using `supports`
- any one-page summary about the company using `summarizes`
- any thesis cards about the company using `tests`
- any strategic investment memo about the company using `supports`

### Competitor card
Should link to:
- the target company card using `compares_with`
- the competitor matrix where it appears using `supports`
- any market map snapshot where it occupies a layer using `related_to`
- any thesis card regarding its threat or advantage using `tests`

### Industry card
Should link to:
- the relevant market map using `supports`
- focal company cards in that industry using `related_to`
- any thesis cards about structural market views using `tests`
- one-page summaries that condense the market view using `summarizes`

### Competitor matrix
Should link to:
- the focal company card using `focuses_on`
- all included competitor cards using `compares_with`
- the related industry card using `related_to`
- the one-page summary or report derived from it using `supports`

### Thesis card
Should link to:
- the focal company, industry, or market map using `tests`
- any supporting company card, industry card, or matrix using `supports`
- the decision log that adopted or rejected the thesis using `records_decision_for`
- the risk register tracking what could break the thesis using `tracks_risk_for`

### Risk register
Should link to:
- the decision log or strategic investment memo it belongs to using `tracks_risk_for`
- the thesis card it could invalidate using `tests`
- the company card or industry card it concerns using `focuses_on`

### Decision log
Should link to:
- the one-page summary that states the conclusion using `summarizes`
- the thesis card that informed the decision using `records_decision_for`
- the risk register tracking future failure modes using `tracks_risk_for`
- the core company card, market map, or investment memo used to make the decision using `supports`

### Strategic investment memo
Should link to:
- the focal company card using `focuses_on`
- relevant industry card using `supports`
- relevant competitor matrix using `supports`
- thesis card using `tests`
- risk register using `tracks_risk_for`
- decision log if a go/no-go view was reached using `records_decision_for`

## 3. Link block format

When storage is available, use explicit metadata fields. A simple portable format is:

```yaml
artifact_id: ""
artifact_type: ""
links:
  - relation: "focuses_on|compares_with|supports|summarizes|derived_from|tests|tracks_risk_for|records_decision_for|updates|related_to"
    target_artifact_id: ""
    note: ""
```

## 4. Save-ready link block when storage is unavailable

Append this block after the artifact:

```yaml
link_block:
  focal_entity: ""
  related_artifacts:
    - relation: "focuses_on"
      target_name: ""
      target_type: "company_card"
      note: ""
    - relation: "compares_with"
      target_name: ""
      target_type: "competitor_card"
      note: ""
```

## 5. Linking workflow

After creating any reusable artifact:
1. Identify the focal entity.
2. Identify whether the artifact compares, summarizes, supports, or tests something.
3. Add at least 2 to 5 links if reusable neighboring artifacts exist.
4. If no neighboring artifacts exist yet, note the most likely future links.
5. If a later artifact supersedes the current one, use `updates` instead of silently replacing it.

## 6. Cross-artifact bundles

Common bundles to create together:

### Company understanding bundle
- company card
- industry card
- competitor matrix
- one-page summary

### Investment bundle
- company card
- industry card
- strategic investment memo
- thesis card
- risk register
- decision log

### Market landscape bundle
- industry card
- market map snapshot
- competitor cards
- competitor matrix
- one-page summary

### Performance diagnosis bundle
- company card
- operating diagnosis report
- thesis card
- risk register
- one-page summary

## 7. Anti-patterns

Avoid these mistakes:
- storing a competitor matrix without linking the focal company
- writing a thesis card without linking the evidence that supports it
- creating a decision log without linking the thesis and risk register
- overwriting a prior artifact without using `updates`
- creating long reports without a compact linked summary
