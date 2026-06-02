# Workflows

## 1. Standard commercial analysis workflow

1. Define the brief.
2. Route the task to a primary analysis mode.
3. Build an issue tree.
4. Collect evidence in priority order.
5. Choose frameworks that match the issue tree.
6. Synthesize section-level judgments.
7. Produce a decision-ready output.
8. Record reusable findings for future memory or knowledge-base storage when available.

## 2. Conditional routing

### If the user gives only a company name
Infer a default company-research brief:
- company profile card
- business model
- operating model
- competitor set
- key risks
- short conclusion

First artifact: draft the company card before expanding.

### If the user gives a company plus industry or market
Start with company research, but add industry context only to the extent needed to explain the company.

### If the user gives a business question
Turn the question into an issue tree before gathering sources. Also create a short hypothesis list if the answer is not obvious.

### If the user uploads documents or spreadsheets
Start by extracting the most relevant evidence from those materials. Use outside research only to fill gaps or verify current facts.

### If the user asks for a competitor report
Define the competitor universe first. Do not start with a comparison table before explaining who belongs in scope and why.

### If the user asks for something fast
Default to one of these quick outputs first:
- company profile card
- competitor matrix
- one-page executive summary
- issue tree plus hypothesis list

## 3. Report assembly workflow

1. Draft the executive summary first.
2. Build the report body around 3 to 5 high-conviction findings.
3. Add evidence and counterpoints.
4. End with implications, options, or recommendations.

## 4. Confidence scoring

Use a simple confidence scale when the topic is ambiguous or evidence quality varies:
- high: multiple strong sources, consistent evidence, current data
- medium: enough evidence for a directional conclusion but some gaps remain
- low: limited evidence, important assumptions still unverified

## 5. What to persist when long-term storage is available

### Memory candidates
- preferred report structure
- preferred analytical frameworks
- tone and level of brevity
- recurring industries of interest
- standing decision criteria such as strategic-fit-first or financially conservative

### Knowledge-base candidates
- industry snapshots
- company cards
- competitor cards
- prior conclusions and what evidence supported them
- reusable market maps and comparison matrices


## 6. Reusable artifact workflow

After any substantial analysis, decide whether one or more reusable artifacts should be created:
- if the focal company is important -> create or update a company card
- if competitor insights will likely recur -> create competitor cards and a competitor matrix
- if the output must be read quickly by leaders -> create a one-page executive summary
- if the work is about prioritizing strategic options -> create a growth opportunity map
- if the work is investment-oriented -> create a strategic investment memo or memo summary

If durable storage is unavailable, append a save-ready block using the schemas in `references/persistence-schemas.md`.


## 7. Execution assistant playbooks

Use these fast-start moves to improve speed and usability. Produce the smallest high-value artifact first, then expand.

### If the input is only one company name
1. Draft a company card.
2. Add 3 to 5 priority questions to verify.
3. Decide whether the next best expansion is business model, operating model, or competitor view.

### If the input lists multiple companies
1. Draft a competitor matrix.
2. State why each company is in scope.
3. Highlight the 2 to 4 dimensions that matter most for the decision.

### If the input is an open business question
1. Restate the question as a decision problem.
2. Produce an issue tree.
3. Produce a hypothesis list.
4. Then research only the branches that can change the conclusion.

### If the input is a growth question
1. Draft a growth opportunity map.
2. Add a short validation plan.
3. Rank opportunities by potential, feasibility, and time to impact.

### If the input is a performance problem
1. Draft an operating diagnosis skeleton.
2. Separate symptoms from hypothesized root causes.
3. Identify the leading indicators that would confirm or reject each cause.

### If the input is investment-oriented
1. Draft a strategic investment memo skeleton.
2. Add a diligence checklist.
3. Explicitly mark what is known, inferred, and missing.

### If the input is document-heavy
1. Extract findings from the user materials first.
2. Convert findings into a brief and one reusable artifact.
3. Use external research only to verify freshness or fill critical gaps.


## 8. Startup prompt workflow

Before broad research, choose the closest recurring starter from `references/startup-prompt-library.md`.

- company name only -> company analysis starter
- multiple companies or comparison request -> competitor analysis starter
- how-the-model-works request -> business model breakdown starter
- underperformance question -> operating diagnosis starter
- growth question -> growth opportunity starter
- invest/partner/acquire question -> strategic-investment starter
- broad why/should/whether question -> open-question starter
- document-heavy input -> document-heavy starter
- leadership-summary request -> executive-summary starter

Use the starter to produce the first compact artifact, then expand only where added detail would change the recommendation.

## 9. Asset-linking workflow

After creating any save-worthy artifact:
1. Identify the focal entity or decision.
2. Identify the most important neighboring artifacts.
3. Add explicit links using the rules in `references/asset-linking-rules.md`.
4. If true storage is unavailable, append a save-ready link block.
5. If the new artifact supersedes an older one, mark it as an update rather than replacing history.


## 10. Semi-automatic knowledge deposition workflow

After the main deliverable is drafted, decide whether reusable knowledge should also be emitted. Use `references/knowledge-deposition-actions.md` for the exact bundle.

Default action by task type:
- company analysis -> company card + one-page summary
- competitor analysis -> competitor matrix + one-page summary
- industry research -> industry card + one-page summary
- business model breakdown -> company card update + one-page summary
- operating diagnosis -> operating diagnosis report or skeleton + risk register + one-page summary
- growth prioritization -> growth opportunity map + one-page summary
- strategic investment -> strategic investment memo + thesis card + risk register + one-page summary
- decision-oriented work -> decision log + one-page summary
- document-heavy work -> finding list + one save-ready artifact

Add supporting assets when they materially improve reuse:
- competitor cards when competitors were discussed in depth
- industry card when market structure shapes the conclusion
- thesis card when the answer forms a reusable claim
- decision log when a choice or ranking was made
- risk register when uncertainty could invalidate the conclusion

If the user did not request the extra artifacts explicitly, keep them concise and present them after the main answer under a short heading such as `建议沉淀的分析资产`.

When persistence is unavailable:
1. output the compact asset inline or as a save-ready block
2. add a link block
3. label the artifact as `new artifact` or `update`
4. note what changed if it updates prior work


## 11. Freshness and refresh workflow

Before reusing any prior artifact or saving a new one for future reuse:
1. classify the artifact as `current`, `watch`, `refresh soon`, or `stale`
2. decide whether the right action is `reuse`, `append`, `refresh`, `supersede`, or `archive`
3. raise refresh priority when the artifact is tied to a live decision, a fast-moving company, recent funding, pricing changes, regulation, product launches, or market-share shifts
4. lower refresh priority for slower-moving structural assets such as mature industry cards unless a new event materially changes the view
5. when updating an asset, add a short `update note` that states what changed, what stayed stable, and what evidence drove the refresh

Use `references/freshness-and-refresh-policy.md` for default review windows and priority rules.

## 12. Version-management workflow

When a reusable artifact already exists or the current work clearly updates prior reasoning:
1. decide whether the change is minor or major
2. choose whether to keep the same version line or create a new version
3. preserve one clear `latest` artifact for reuse
4. keep prior reasoning visible when it materially affects interpretation
5. append a compact version note or version block when storage is unavailable

Use `references/version-management-policy.md` for version labels, prior-version handling, and latest-view rules.

## 13. Decision-closure workflow

After the main analysis and any companion assets are drafted:
1. state the current recommendation or provisional recommendation
2. list the 1 to 3 most relevant decision options if more than one path is viable
3. calibrate confidence and say why it is not higher
4. list the assumptions or disconfirming signals that could change the view
5. name the next highest-value research, diligence, or execution actions
6. name the reusable assets that should be created, updated, refreshed, superseded, archived, or left unchanged
7. if the topic remains live, give a review trigger or next review date

Use `references/decision-closure-and-next-actions.md` for the exact closeout format.

Default closeout emphasis by task type:
- company analysis -> attractiveness, watch status, and next asset to refresh
- competitor analysis -> who is advantaged, where differentiation remains, and which competitor artifacts should change
- industry research -> market attractiveness, structural shifts, and whether the industry card or market map should refresh
- business model breakdown -> durability of the model, top validation needs, and whether the company card or thesis card should change
- operating diagnosis -> root-cause ranking, no-regret actions, and whether the risk register or decision log should update
- growth prioritization -> top opportunity wedge, first test, and whether the growth map or thesis card should update
- strategic investment -> go / no-go / watch / diligence-more view, thesis kill criteria, and whether the memo, thesis, risk, and decision artifacts need version updates
