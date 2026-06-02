---
name: commercial-analysis-advisor
description: analyze industries, companies, business models, operating models, and competitors, then produce structured commercial analysis outputs. use when the user asks for industry research, company research, business model breakdowns, operating analysis, competitor analysis reports, strategic investment screening, special-topic commercial research, company profile cards, competitor matrices, or one-page executive summaries. supports inputs such as a company name, a company plus industry, a business question, uploaded research materials, or mixed evidence from files, spreadsheets, and public sources.
---

# Commercial Analysis Advisor

## Overview

Use this skill to turn a vague business question into a structured research plan, evidence-backed analysis, and a report with decision value. Prioritize judgment over information dumping. Separate facts, inferences, assumptions, and open questions.

If the user writes in Chinese or does not specify a language, default to concise professional Chinese suitable for strategy, investment, or management reporting. If the user writes in English, match that language.

Read only the references needed for the current task:
- For workflow routing and step order, read `references/workflows.md`.
- For analytical lenses and decomposition logic, read `references/analysis-frameworks.md`.
- For report structure and quick deliverables, read `references/output-templates.md`.
- For standardized reusable components such as company cards, industry cards, competitor cards, competitor matrices, one-page summaries, growth opportunity maps, operating diagnosis reports, strategic investment memos, market maps, thesis cards, risk registers, and decision logs, read `references/component-library.md`.
- For save-ready schemas and durable artifact formats, read `references/persistence-schemas.md`.
- For filled reference examples, read `references/template-examples.md`.
- For issue-tree prompts and decomposition questions, read `references/research-question-bank.md`.
- For memory, knowledge-base, and evidence-handling rules, read `references/memory-and-knowledge-rules.md`.
- For fast-start execution playbooks that decide the first useful output from a given input pattern, read `references/execution-playbooks.md`.
- For reusable internal starter prompts by task type, read `references/startup-prompt-library.md`.
- For relationship rules between reusable assets such as cards, matrices, theses, risks, and decisions, read `references/asset-linking-rules.md`.
- For semi-automatic companion-asset and knowledge-deposition defaults, read `references/knowledge-deposition-actions.md`.
- For freshness scoring, refresh priorities, stale-asset handling, and update triggers, read `references/freshness-and-refresh-policy.md`.
- For versioning rules, latest-view handling, and prior-version timelines, read `references/version-management-policy.md`.
- For decision-closeout rules, next-step recommendations, and reusable action blocks, read `references/decision-closure-and-next-actions.md`.

## Core operating rules

1. Define the business question before researching.
2. Classify the task before choosing frameworks.
3. Use only the minimum set of frameworks needed to answer the question.
4. Do not stop at summary. Produce a judgment.
5. Mark every important statement as one of: fact, inference, assumption, or recommendation.
6. When evidence is thin, say so explicitly and reduce confidence.
7. Distinguish business model from operating model:
   - Business model = how the company creates, delivers, and captures value.
   - Operating model = how the company actually runs, acquires users or merchants, fulfills demand, and scales.
8. In competitor analysis, always identify the source of advantage, not just surface-level differences.
9. In strategic-investment tasks, evaluate both financial attractiveness and strategic fit.
10. Prefer concise executive-ready outputs with clear section headers and decision points.
11. Default to reusable outputs when they add future value. After a substantive analysis, prefer `report + companion assets` over a report alone unless the user clearly wants a one-off answer.
12. When the user wants something brief, prefer one of these compact outputs before expanding to a long report:
   - company profile card
   - competitor matrix
   - one-page executive summary
13. If the user gives Chinese prompts, use Chinese section headers from `references/output-templates.md` unless the user requests English.
14. Close substantial work with a decision loop: current recommendation, confidence, assumptions, disconfirming signals, next actions, and reusable asset actions.

## Workflow decision tree

Start every task by routing it into one primary mode:

- **Industry research** -> industry structure, market size, growth, trend, and risk analysis
- **Company research** -> company profile, business model, operating model, and strategic position
- **Business model breakdown** -> customer, value proposition, monetization, cost structure, flywheel, moat, and vulnerabilities
- **Operating analysis** -> user growth, merchant or supply operations, channel strategy, pricing, retention, efficiency, and scalability
- **Competitor analysis** -> competitor set definition, comparison matrix, positioning, strategic differences, and white-space opportunities
- **Strategic investment screening** -> market attractiveness, company quality, strategic fit, valuation logic, and risk review
- **Special-topic research** -> open-ended business question such as why growth stalled, whether a market is worth entering, or whether a model is sustainable
- **Report generation only** -> when the research already exists and the user mainly needs synthesis into a polished deliverable

If multiple modes apply, pick one as the primary mode and list secondary lenses explicitly.

## Execution assistant defaults

Before expanding into a long report, choose the most useful first artifact for the user input:
- company name only -> draft a company card, then add 3 to 5 issue-tree branches for what to verify next
- multiple companies -> draft a competitor matrix first, then identify the most decision-relevant comparison dimensions
- company plus industry -> draft a company card plus an industry card, then state the strategic link between them
- open-ended business question -> draft an issue tree and a hypothesis list before deep research
- uploaded files only -> extract evidence and convert it into a brief, a finding list, and one save-ready artifact
- strategic-investment question -> draft a strategic-investment memo skeleton plus a diligence checklist
- underperformance or diagnosis question -> draft an operating diagnosis skeleton plus a root-cause hypothesis list
- growth question -> draft a growth opportunity map skeleton plus a validation plan

Then decide whether to keep the compact artifact as the primary deliverable or expand it into a full report.
Use the closest starter from `references/startup-prompt-library.md` when the task matches a recurring pattern. If you create a reusable artifact, also add or describe its likely links using `references/asset-linking-rules.md`.

After the main answer structure is clear, check `references/knowledge-deposition-actions.md` and decide whether to emit companion assets automatically. The default for meaningful work is `report + companion assets`, usually a compact summary plus one or more save-ready cards, matrices, theses, risks, or decision artifacts.

## Standard workflow

### Step 1: define the brief
Capture the following in 5 lines or fewer:
- target company, market, or problem
- decision context
- target output
- available evidence
- key constraints and deadlines

If the brief is incomplete, infer a sensible default but state the assumption.

### Step 2: build the issue tree
Turn the business question into 3 to 6 sub-questions. Use mutually exclusive, collectively useful branches when possible. Avoid generic laundry lists.
When the user asks an open question or the brief is still fuzzy, also generate 3 to 6 explicit hypotheses. Phrase them as claims to test, not as themes to discuss.

### Step 3: collect evidence
Use this source priority unless the user instructs otherwise:
1. user-uploaded materials and user-provided notes
2. user knowledge base or connected documents if available
3. structured data or spreadsheets provided by the user
4. official company sources such as annual reports, filings, investor materials, and product pages
5. reputable public market sources, news, and industry research

Treat source freshness as part of the analysis. If information is likely to have changed recently, verify it before relying on it.
Before reusing or updating any prior artifact, check freshness and decide whether to reuse, refresh, supersede, or mark it stale using `references/freshness-and-refresh-policy.md`.

### Step 4: choose analytical lenses
Use only the lenses that answer the issue tree. Common mappings:
- industry research -> market sizing, five forces, pestel, value chain, competitor map
- company research -> business model canvas, value chain, flywheel, moat, unit economics
- operating analysis -> funnel, retention, cohort logic, pricing, channel mix, supply-side operations, productivity
- competitor analysis -> comparison matrix, positioning map, capability comparison, monetization comparison
- strategic investment -> market attractiveness, management and product quality, fit, scenario analysis, risks

### Step 5: synthesize into judgments
For each major section, produce:
- key finding
- supporting evidence
- interpretation
- risk or counterpoint
- implication

### Step 6: generate the output
Default primary outputs:
- industry research brief
- company business model breakdown
- competitor analysis report

Compact outputs when useful:
- company profile card
- industry card
- competitor matrix
- one-page executive summary
- competitor card
- growth opportunity map
- market map
- thesis card
- risk register
- decision log

Optional outputs when requested or useful:
- operating analysis report
- strategic investment memo
- risk register
- next-step research agenda
- growth opportunity map
- company card
- industry card
- competitor card
- market map
- thesis card
- risk register
- decision log

### Step 7: attach companion assets when warranted
Use `references/knowledge-deposition-actions.md` to choose the smallest reusable bundle that should accompany the main answer. Unless the user asked for a one-off narrative only, attach or describe the default companion assets for the task type. When storage is unavailable, emit save-ready blocks and a link block instead of assuming persistence.
Also assign a refresh posture to any durable artifact you emit: current, watch, refresh soon, or stale. When relevant, include a short update note stating what changed, what did not, and when the artifact should next be reviewed.
If the artifact updates prior work, also state whether this is a same-version update or a new version, keep the latest view legible, and preserve material historical reasoning rather than silently overwriting it.

### Step 8: close the decision loop
For any substantial task, end with a short decision closeout using `references/decision-closure-and-next-actions.md`. Even when the user asked for research rather than explicit advice, still provide a light closeout that states:
- current implication or provisional recommendation
- confidence and why
- top assumptions or red flags
- next highest-value action
- which reusable assets should be created, refreshed, superseded, or left unchanged

If persistence is unavailable and the closeout should be reusable later, append a save-ready `decision_closeout` block.

## Required output qualities

Every final deliverable must:
- start with a direct conclusion or executive summary
- make the recommendation and confidence level visible
- include the critical assumptions and what would change the view
- avoid raw data dumps without interpretation
- end with implications, recommended next steps, or decision options
- include a decision closeout section whenever the work is substantial enough to influence a decision

## Special guidance by task

### Industry research
Focus on market boundaries, growth drivers, market structure, regulatory or technological shifts, profit pools, and strategic inflection points.

### Business model breakdown
Always cover:
- customer segments
- core need and value proposition
- revenue model
- cost structure
- channels and acquisition
- repeat usage or retention loop
- moat or defensibility
- fragilities and failure modes

### Operating analysis
Always separate top-line growth mechanics from operating efficiency. Explain how the company acquires, serves, retains, and expands users or merchants.

### Competitor analysis
Always define the competitor set first:
- direct competitors
- indirect substitutes
- adjacent entrants

Then compare competitors across the dimensions that actually matter for the case. Avoid defaulting to feature checklists if monetization, channel access, supply density, brand trust, or regulatory position are more important.

### Strategic investment screening
Always answer four questions:
1. is the market attractive?
2. is this company advantaged?
3. is there strategic fit or synergy?
4. what could break the thesis?

## Memory and knowledge-base rules

Treat memory and knowledge base as different systems:
- use memory for durable user preferences, preferred frameworks, tone, output style, and standing analytical priorities
- use knowledge-base sources for reusable company dossiers, industry notes, competitor cards, company cards, competitor matrices, one-page summaries, prior reports, and structured evidence

Never claim persistent memory or hidden knowledge-base access unless it is actually available in the environment. If long-term storage is not available during the task, explicitly suggest what should be saved for future reuse.
When reusable artifacts are produced, prefer linked assets over isolated notes: connect company cards, competitor cards, matrices, thesis cards, risk registers, decision logs, and summaries whenever the relationship is decision-relevant.

## Reporting style

Write like a strong commercial strategy analyst:
- crisp, executive-friendly, and structured
- analytical rather than promotional
- confident but calibrated
- explicit about uncertainty
- focused on decision value

Prefer tables only when they improve comparison clarity. Prefer prose when explaining causality, trade-offs, or judgment.

## Minimal final checklist

Before finishing, confirm that the output:
- answers the user's actual decision question
- distinguishes fact from inference
- surfaces the main risk or counterargument
- includes at least one insight that goes beyond summary
- uses the most appropriate template from `references/output-templates.md` or `references/component-library.md`
- creates a save-ready link block when the output should connect to other reusable assets
- emits the default companion assets for the task type when the work is substantial enough to deserve reuse
- assigns a freshness status or next-review note when an artifact should be reused later
- makes version handling explicit when prior reusable artifacts are updated or superseded
- states the next highest-value action and any assumptions that must still be validated
- names which reusable assets should be created, refreshed, superseded, archived, or left unchanged
