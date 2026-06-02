# Semi-Automatic Knowledge Deposition Actions

Use this file when deciding which reusable assets should be emitted alongside the main answer. The goal is to make every meaningful analysis leave behind structured artifacts that can be reused, updated, linked, and audited later.

## Principle

Do not end with only a report when the work clearly creates reusable knowledge. Default to `report + companion assets` unless the user explicitly wants a one-off answer.

Think in three output modes:
- `asset-first` -> start with cards, matrices, issue trees, or memo skeletons before any long report
- `report + companion assets` -> default mode for most substantive analyses
- `report only` -> use only when the user wants a one-time narrative and reusable assets would add little value

## Default deposition rule

When a task produces a conclusion that is likely to matter again, append or describe the minimum reusable asset bundle.

Minimum bundle means:
- one compact summary artifact
- one focal entity artifact
- one supporting artifact if comparison, risk, or thesis matters
- a link block when storage is unavailable

## 1. Company analysis deposition actions

### Trigger
Use after company research, company profile work, or business model breakdown.

### Default companion assets
- company card
- one-page executive summary

### Add if relevant
- competitor matrix if at least 2 meaningful competitors were discussed
- thesis card if the analysis formed a durable view on moat, growth, monetization, or risk
- industry card if the market context materially shaped the conclusion

### Example closing action
After the main answer, append:
1. a compact company card
2. a one-page summary
3. a save-ready link block pointing to the industry card and competitor matrix if applicable

## 2. Competitor analysis deposition actions

### Trigger
Use after competitor comparison, positioning, or white-space work.

### Default companion assets
- competitor matrix
- one-page executive summary

### Add if relevant
- competitor card for each major competitor discussed in depth
- company card for the focal company if not already present
- market map snapshot if the analysis involved category layers or strategic whitespace
- thesis card if the comparison supported a durable strategic claim

### Minimum expectation
A competitor analysis should rarely end without a competitor matrix.

## 3. Industry research deposition actions

### Trigger
Use after industry, category, or market-structure research.

### Default companion assets
- industry card
- one-page executive summary

### Add if relevant
- market map snapshot if player layers, congestion, or whitespace were discussed
- thesis card if the work formed a strong structural view such as "profit pools are shifting upstream"
- company card links for focal companies analyzed through the industry lens

## 4. Business model breakdown deposition actions

### Trigger
Use after explaining how a company creates, delivers, and captures value.

### Default companion assets
- company card update
- one-page executive summary

### Add if relevant
- thesis card for the main monetization or moat view
- competitor matrix if the analysis compared multiple models
- industry card if value capture depends heavily on market structure

### Writing note
Do not repeat the full report. Capture the reusable logic in short fields.

## 5. Operating diagnosis deposition actions

### Trigger
Use after diagnosing why growth slowed, retention fell, supply weakened, margins compressed, or execution broke down.

### Default companion assets
- operating diagnosis report or skeleton
- one-page executive summary
- risk register

### Add if relevant
- thesis card for each priority root-cause hypothesis
- decision log if the analysis led to a prioritization choice
- company card update if the operating issue materially changes the company view

### Minimum expectation
A diagnosis should rarely end without a risk register or a root-cause hypothesis list.

## 6. Growth opportunity deposition actions

### Trigger
Use after prioritizing growth levers, market-entry options, or monetization opportunities.

### Default companion assets
- growth opportunity map
- one-page executive summary

### Add if relevant
- thesis card for the top 1 to 3 growth bets
- decision log if opportunities were explicitly ranked or selected
- market map snapshot if the opportunity depends on category whitespace
- company card update if the opportunity changes strategic positioning

## 7. Strategic investment deposition actions

### Trigger
Use after any invest, acquire, partner, or track decision.

### Default companion assets
- strategic investment memo
- one-page executive summary
- company card
- thesis card
- risk register

### Add if relevant
- industry card
- competitor matrix
- decision log when a go/no-go or track/no-track view was reached

### Minimum expectation
An investment-oriented answer should almost always produce a thesis card and risk register.

## 8. Document-heavy task deposition actions

### Trigger
Use after the user uploads reports, spreadsheets, notes, diligence materials, or a mixed source pack.

### Default companion assets
- finding list
- cleaned brief
- one save-ready artifact chosen from company card, industry card, competitor matrix, or one-page summary

### Add if relevant
- derived_from link metadata to the source pack
- decision log if the document pack was used to support a recommendation

## 9. Decision-oriented task deposition actions

### Trigger
Use when the answer ends with a strategic choice, prioritization, or recommendation.

### Default companion assets
- one-page executive summary
- decision log

### Add if relevant
- thesis card capturing the claim behind the decision
- risk register tracking what could invalidate the decision
- links to any company card, industry card, or market map used as the evidence base

## 10. How to present companion assets

When the user did not explicitly ask for the companion assets, keep them concise. Good defaults:
- main answer first
- then a short section titled `建议沉淀的分析资产` or `recommended reusable assets`
- include 1 to 3 compact assets inline
- mention the rest as save-ready blocks rather than expanding everything

Use compact formatting. The point is to improve reuse, not to overwhelm the reader.

## 11. When not to auto-deposit

Do not add extra assets when:
- the user explicitly wants a very short answer only
- the question is trivial and unlikely to recur
- the answer is mostly procedural and not a reusable business judgment
- evidence quality is too low to justify saving a durable view

In these cases, mention what would be worth saving only if the user wants to build a knowledge base.

## 12. Save-ready fallback rule

If true long-term storage is unavailable, still output the assets in save-ready form. Prefer:
- compact card or matrix
- short link block
- short update note if this should modify an existing artifact

## 13. Update behavior

When an artifact likely already exists:
- say whether this is a `new artifact` or an `update`
- refresh only the fields changed by new evidence
- note what changed and why
- preserve prior thesis and decision history rather than replacing it silently
