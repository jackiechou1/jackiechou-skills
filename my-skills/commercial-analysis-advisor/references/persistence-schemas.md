# Persistence Schemas and Save Protocol

Use this file when long-term storage is available, or when the user wants a clear format for maintaining a reusable business-analysis knowledge base.

## Principle

Persist structured artifacts, not loose prose. A reusable knowledge base becomes valuable when each item follows the same schema and can be quickly updated.

## 1. Recommended saved artifact types

Persist these items after major analyses:
- company card
- competitor card
- competitor matrix
- one-page executive summary
- industry card
- market map snapshot
- thesis card
- risk register
- decision log
- strategic investment memo summary

## 2. Company card schema

```yaml
artifact_type: company_card
company_name: ""
date_updated: "YYYY-MM-DD"
industry: ""
geography: ""
stage: ""
business_summary: ""
target_customer: []
value_proposition: []
revenue_model: []
core_channels: []
cost_structure_notes: []
core_advantages: []
core_risks: []
main_competitors: []
watch_items: []
analyst_take: ""
confidence_level: "high|medium|low"
source_notes: []
```

## 3. Competitor card schema

```yaml
artifact_type: competitor_card
competitor_name: ""
date_updated: "YYYY-MM-DD"
category_role: "direct|indirect|adjacent"
target_customer: []
positioning: ""
product_or_service: []
monetization: []
distribution: []
operating_strengths: []
strategic_strengths: []
weak_points: []
likely_next_moves: []
threat_level_to_target_company: "high|medium|low"
evidence_notes: []
analyst_take: ""
```

## 4. Industry card schema

```yaml
artifact_type: industry_card
industry_name: ""
date_updated: "YYYY-MM-DD"
market_scope: ""
geography: ""
market_stage: ""
growth_drivers: []
key_demand_drivers: []
profit_pools: []
value_chain_positions: []
competitive_structure: []
entry_barriers: []
major_regulatory_or_tech_shifts: []
key_companies: []
structural_risks: []
analyst_take: ""
confidence_level: "high|medium|low"
source_notes: []
```

## 5. Thesis card schema

```yaml
artifact_type: thesis_card
thesis_name: ""
date_updated: "YYYY-MM-DD"
focal_company_or_market: ""
one_line_claim: ""
thesis_type: "growth|moat|monetization|market-entry|investment|operating-improvement"
why_it_might_be_true: []
key_supporting_evidence: []
key_assumptions: []
disconfirming_signals: []
what_would_change_the_view: []
expected_time_horizon: ""
analyst_take: ""
confidence_level: "high|medium|low"
```

## 6. Market map snapshot schema

```yaml
artifact_type: market_map_snapshot
topic: ""
date_updated: "YYYY-MM-DD"
market_layers: []
key_players_by_layer: {}
congested_layers: []
high_barrier_layers: []
white_space_areas: []
structural_shifts_to_watch: []
analyst_take: ""
confidence_level: "high|medium|low"
```

## 7. Risk register storage rule

A reusable risk register should store:
- target company or project
- risk item
- risk type
- trigger condition
- estimated impact
- leading indicator
- current status
- mitigation action
- owner if available
- date updated

## 8. Decision log storage rule

A reusable decision log should store:
- decision topic
- conclusion reached
- decision date
- core evidence basis
- explicit assumptions
- unresolved questions
- next review date
- what evidence would reopen the decision

## 9. Competitor matrix storage rule

For a reusable competitor matrix, always add:
- target company name
- comparison objective
- key dimensions used
- decision relevance
- date updated

## 10. One-page summary storage rule

A one-page executive summary should store:
- target topic
- one-line conclusion
- top 3 supporting points
- top 2 risks
- next recommended action
- confidence level
- date updated

## 11. Save protocol

When storage is available, save in this order:
1. one-page executive summary
2. company card for the focal company
3. competitor cards for major competitors
4. any reusable competitor matrix
5. industry card if the work answered structural market questions
6. thesis card if a trackable view was formed
7. risk register if the decision carries material uncertainty
8. decision log if the work concluded with a strategic choice

## 12. Update protocol

When a saved artifact already exists:
- keep the prior structure
- update only the fields changed by new evidence
- refresh `date_updated`
- add a short note for what changed and why
- do not overwrite stronger prior evidence with weaker new evidence without saying so
- preserve prior thesis or decision history rather than silently replacing it

## 13. If storage is not available

Create a `save-ready block` at the end of the answer using one of the schemas above so the user can paste it into their own knowledge base.


## 14. Portable link metadata schema

When durable storage supports relationships, store link metadata alongside the artifact:

```yaml
artifact_id: ""
artifact_type: ""
links:
  - relation: "focuses_on|compares_with|supports|summarizes|derived_from|tests|tracks_risk_for|records_decision_for|updates|related_to"
    target_artifact_id: ""
    note: ""
```

## 15. Save-ready link block when storage is unavailable

Append this after the main save-ready block:

```yaml
link_block:
  focal_entity: ""
  related_artifacts:
    - relation: "focuses_on"
      target_name: ""
      target_type: "company_card"
      note: ""
```


## 16. Freshness metadata fields

Whenever an artifact is intended for reuse, add these metadata fields when practical:

```yaml
freshness_status: "current|watch|refresh_soon|stale"
refresh_priority: "high|medium|low"
review_trigger: []
next_review_date: "YYYY-MM-DD"
update_note: ""
source_recency_note: ""
```

Definitions:
- `current` -> evidence is recent enough for active reuse
- `watch` -> still usable, but a known trigger could soon change the view
- `refresh_soon` -> reuse with caution and update before a consequential decision
- `stale` -> do not rely on the artifact without meaningful refresh

## 17. Refresh action protocol

When revisiting an existing artifact, choose one action explicitly:
- `reuse` -> no meaningful change; keep the artifact as-is
- `append` -> add new evidence without changing the core conclusion
- `refresh` -> update fields because new evidence changed part of the view
- `supersede` -> create a new version because the old frame no longer matches reality
- `archive` -> keep for history but do not use operationally

## 18. Default review windows

Use these default review windows unless the user or domain requires something stricter:
- one-page executive summary -> 30 days for live topics, 90 days for slower topics
- company card -> 30 to 90 days depending on change velocity
- competitor card -> 30 to 90 days depending on competitive intensity
- competitor matrix -> 30 days when decisions are active, otherwise 60 to 90 days
- industry card -> 90 to 180 days unless the sector is fast-moving
- thesis card -> review whenever a disconfirming signal appears, otherwise 30 to 90 days
- risk register -> review at every major decision checkpoint or monthly for active situations
- decision log -> review only if new evidence could reopen the decision
- market map snapshot -> 60 to 120 days unless the category is reshaping quickly

## 19. Fast-moving trigger list

Escalate refresh priority when any of these occur:
- funding round, acquisition, restructuring, or major partnership
- pricing change, go-to-market reset, or major channel expansion
- product launch, model release, platform rule change, or policy change
- margin compression, demand shock, retention break, or supply disruption
- a management or investment committee decision depends on the artifact

## 20. Save-ready refresh note format

When storage is unavailable, append a compact refresh note like this:

```yaml
refresh_note:
  action: "refresh"
  freshness_status: "watch"
  refresh_priority: "high"
  what_changed: []
  what_did_not_change: []
  next_review_date: "YYYY-MM-DD"
```

## 19. Version metadata fields

When an artifact will be maintained over time, add these fields when practical:

```yaml
version_label: "v1"
version_kind: "major|minor"
is_latest: true
prior_version_id: ""
change_summary: []
change_reason: ""
confidence_delta: "up|flat|down"
```

## 20. Version action protocol

When revisiting an existing reusable artifact, explicitly choose one:
- same-version update -> small factual or wording change, no material conclusion shift
- new version -> material conclusion, framing, or context change
- archived prior version -> keep for history but not for active reuse

## 21. Save-ready version block

When durable storage is unavailable, append this after the save-ready artifact if versioning matters:

```yaml
version_note:
  artifact_type: "company_card"
  version_label: "v2"
  version_kind: "major"
  action: "supersede|refresh|append"
  prior_version_ref: ""
  change_summary: []
  change_reason: ""
  confidence_delta: "up|flat|down"
  latest_ref: ""
```

## 22. Decision closeout schema

Use this when the recommendation itself should be reusable later:

```yaml
artifact_type: decision_closeout
topic: ""
date_updated: "YYYY-MM-DD"
current_recommendation: ""
recommendation_type: "recommend|conditional_recommend|watch|do_not_recommend_yet"
decision_options: []
confidence_level: "high|medium|low"
key_assumptions: []
disconfirming_signals: []
next_actions: []
asset_actions:
  - artifact_type: "company_card"
    action: "refresh|new|update|supersede|archive|no_change"
    note: ""
next_review_date: "YYYY-MM-DD"
source_notes: []
```

## 23. Save-ready decision closeout block

When durable storage is unavailable, append this after the main answer if the user will likely revisit the decision:

```yaml
decision_closeout:
  topic: ""
  date_updated: "YYYY-MM-DD"
  current_recommendation: ""
  recommendation_type: "recommend|conditional_recommend|watch|do_not_recommend_yet"
  decision_options: []
  confidence_level: "high|medium|low"
  key_assumptions: []
  disconfirming_signals: []
  next_actions: []
  asset_actions:
    - artifact_type: ""
      action: ""
      note: ""
  next_review_date: "YYYY-MM-DD"
```
