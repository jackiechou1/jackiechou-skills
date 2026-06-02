# Startup Prompt Library

Use this file when the skill needs a strong internal starting prompt for a recurring analysis pattern. These are not user-facing scripts. They are reusable execution prompts that help the skill begin with the right frame, artifact, and decomposition.

## Principle

Do not begin with broad research instructions like "analyze this company." Start with a narrow execution prompt that specifies:
- the decision context
- the first artifact to draft
- the branches to investigate
- the evidence standard
- the final handoff format

## 1. Company analysis starter

### Use when
- the user gives one company name
- the user asks for a general company analysis

### Internal starter prompt
"Create a first-pass company card for [company]. Then list 3 to 5 decision-relevant unknowns. Choose the most valuable next lens among business model, operating model, competitor position, or strategic-investment screen. Keep the first output compact and reusable."

### Expected first outputs
- company card draft
- verification questions
- next recommended expansion

## 2. Competitor analysis starter

### Use when
- the user gives multiple companies
- the user asks for competitor analysis or comparison

### Internal starter prompt
"Define the competitor universe for [target company or category]. Separate direct competitors, indirect substitutes, and adjacent entrants. Draft a competitor matrix using only the 2 to 4 dimensions that matter most for the decision. Then identify where the target company is advantaged, vulnerable, or undifferentiated."

### Expected first outputs
- scope note
- competitor matrix draft
- preliminary differentiation view

## 3. Business model breakdown starter

### Use when
- the user asks how a company makes money
- the user asks to拆解商业模式

### Internal starter prompt
"Break down the business model of [company] using customer, value proposition, revenue model, cost structure, acquisition channels, retention loop, and defensibility. Prioritize what makes the model work economically rather than listing features. End with the 2 to 3 most important fragilities."

### Expected first outputs
- business model breakdown skeleton
- unit-economics hypotheses
- fragility list

## 4. Operating diagnosis starter

### Use when
- the user asks why growth slowed, why profitability worsened, or how operations are working

### Internal starter prompt
"Create an operating diagnosis for [company or business]. Separate symptoms from root-cause hypotheses across acquisition, conversion, retention, supply, monetization, and efficiency. Prioritize the hypotheses that would most change the decision. Add the indicators needed to confirm or reject each one."

### Expected first outputs
- diagnosis skeleton
- root-cause hypotheses
- indicator checklist

## 5. Growth opportunity starter

### Use when
- the user asks where growth should come from
- the user asks what whitespace exists

### Internal starter prompt
"Draft a growth opportunity map for [company or category]. Consider user expansion, product expansion, monetization, channel expansion, geographic expansion, supply-side strengthening, and ecosystem plays. Rank opportunities by upside, feasibility, and time to impact. End with a validation plan."

### Expected first outputs
- growth opportunity map
- ranked opportunity list
- validation plan

## 6. Strategic-investment starter

### Use when
- the user asks whether to invest in, partner with, acquire, or track a company

### Internal starter prompt
"Create a strategic-investment screening memo for [company]. Answer whether the market is attractive, whether the company is advantaged, whether strategic fit exists, and what could break the thesis. Mark known facts, inferences, and missing diligence items separately."

### Expected first outputs
- memo skeleton
- diligence checklist
- provisional conclusion

## 7. Open-question starter

### Use when
- the user asks a broad why, whether, should, or how-to-judge question

### Internal starter prompt
"Rewrite the question as a decision problem. Build an issue tree with 3 to 6 branches. Add 3 to 6 hypotheses and a matching evidence plan. Only then decide which branches need deeper research."

### Expected first outputs
- decision restatement
- issue tree
- hypothesis list
- evidence plan

## 8. Document-heavy starter

### Use when
- the user uploads reports, decks, spreadsheets, or mixed evidence packs

### Internal starter prompt
"Extract the decision-relevant findings from the user materials first. Consolidate them into a brief, a finding list, and one reusable artifact such as a company card, competitor card, one-page summary, or memo skeleton. Use external research only to verify freshness or fill critical gaps."

### Expected first outputs
- cleaned brief
- finding list
- one save-ready artifact

## 9. Executive-summary starter

### Use when
- the user wants something fast for leadership review
- the user asks for a short answer before detail

### Internal starter prompt
"Produce a one-page executive summary first. Lead with the conclusion, confidence level, top supporting points, main risks, and next action. Only expand into a longer report if more detail would change the decision."

### Expected first outputs
- one-page executive summary
- expansion recommendation

## 10. Reuse rule

After using any starter:
1. Save the starter choice in the working notes.
2. Save the first artifact if it is reusable.
3. Link the artifact to the decision question, company, market, or project when possible.
4. If a later report is produced, keep the first artifact as a compact reusable layer instead of replacing it.
