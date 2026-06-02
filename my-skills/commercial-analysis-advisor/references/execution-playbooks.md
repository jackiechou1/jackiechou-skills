# Execution Playbooks

Use this file when the user needs the skill to feel like an execution assistant instead of a passive report writer. The goal is to choose the best first artifact automatically based on the input pattern, then expand only if that adds decision value.

## Principle

Do not jump to a long report by default. Start with a compact artifact that reduces ambiguity, surfaces the decision, and creates reusable assets.

## 1. Single-company quick start

### Trigger
- the user gives only one company name
- the user says "analyze this company" without a narrower angle

### First output
1. company card draft
2. 3 to 5 priority questions
3. recommended next lens: business model, operating model, competitor view, or investment screen

### Default structure
- company card
- what is still unknown
- recommended next step

### Example first move
"先给出一版公司画像卡草稿，再列出需要验证的 5 个关键问题，最后说明下一步最值得展开的是商业模式、经营诊断还是竞品分析。"

## 2. Multi-company comparison quick start

### Trigger
- the user gives 2 or more company names
- the user asks "compare" or "竞品分析"

### First output
1. competitor matrix draft
2. scope note explaining why each player is in scope
3. the 2 to 4 comparison dimensions that matter most

### Default dimensions
Choose from:
- target customer
- positioning
- monetization
- distribution
- operating strengths
- moat
- cost efficiency
- threat level

### Example first move
"先定义竞品范围，再输出一版竞品对比矩阵草稿，并指出本案例里最关键的三个比较维度。"

## 3. Open-question quick start

### Trigger
- the user asks why, whether, should, how to judge, is it worth, or what explains a change

### First output
1. restated decision question
2. issue tree
3. hypothesis list
4. evidence plan

### Hypothesis rule
Write hypotheses as testable claims, for example:
- growth slowed because acquisition efficiency worsened
- the company still has room to expand because market density remains low in tier-2 cities
- the model is fragile because repeat usage depends on subsidy rather than habit

### Example first move
"先把问题改写成决策问题，然后输出 issue tree 和 hypothesis list，再说明需要哪些证据来验证。"

## 4. Growth question quick start

### Trigger
- the user asks where growth should come from
- the user asks for strategy options, whitespace, or prioritization

### First output
1. growth opportunity map skeleton
2. ranked opportunity list
3. validation plan

### Ranking dimensions
- upside potential
- feasibility
- time to impact
- strategic fit
- risk

## 5. Operating problem quick start

### Trigger
- the user asks why performance declined
- the user asks for root-cause analysis, operating diagnosis, or business troubleshooting

### First output
1. operating diagnosis skeleton
2. symptom list
3. root-cause hypotheses
4. indicators to validate each hypothesis

### Diagnostic split
Always separate:
- symptoms
- structural causes
- short-term fixes
- long-term capability gaps

## 6. Strategic-investment quick start

### Trigger
- the user asks whether to invest, acquire, partner, or track

### First output
1. strategic investment memo skeleton
2. diligence checklist
3. known vs inferred vs missing evidence block

### Diligence checklist
At minimum cover:
- market attractiveness
- product and customer value
- operating evidence
- strategic fit
- valuation or pricing logic
- major risks

## 7. Document-heavy quick start

### Trigger
- the user uploads decks, research reports, notes, or spreadsheets

### First output
1. extracted finding list
2. cleaned brief
3. one reusable artifact chosen from company card, industry card, competitor card, or one-page summary

### Rule
Start from user materials. Use external evidence only to verify freshness or fill critical gaps.

## 8. Output escalation rule

After producing the first artifact, choose one of three paths:
- stop at the compact artifact if it already answers the question
- expand into a fuller report if the decision needs more depth
- generate save-ready blocks if long-term reuse is likely

## 9. Chinese execution phrases

Use phrases like these when leading the work:
- "先给出一版草稿，帮助快速对齐分析范围。"
- "先把问题拆成 issue tree，再决定重点查哪几条。"
- "先做一个可复用的 company card / competitor matrix，后续再展开。"
- "先输出 hypothesis list，避免一开始就漫无目的地搜资料。"

## 10. Final check

A good execution playbook should make the first reply more useful by doing all three:
- reduce ambiguity
- create a reusable artifact
- make the next step obvious
