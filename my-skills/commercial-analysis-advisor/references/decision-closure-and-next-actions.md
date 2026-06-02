# Decision Closure and Next Actions

Use this file when the task is decision-oriented or when the output should end with a clear management-grade closeout instead of a loose summary.

## Principle

Do not end with analysis alone. Close the loop by translating the analysis into a recommendation, a bounded set of options, the assumptions that still matter, and the next actions needed to de-risk the decision.

## 1. Default closeout block

After any substantial analysis, end with a short closeout section containing:
- recommendation or provisional recommendation
- decision options if more than one path is viable
- confidence level and why
- top assumptions that must hold
- top disconfirming signals or red flags
- next research or diligence actions
- reusable assets to create, refresh, or supersede
- review trigger or next review date if the decision is live

When the user explicitly wants only research, keep the closeout short. When the user wants advice, make the closeout explicit and actionable.

## 2. Decision closeout template

Use this compact format by default:

```markdown
## 决策闭环

**当前建议**
- [one-line recommendation]

**可选路径**
- 路径 A: [what it is and when it makes sense]
- 路径 B: [what it is and when it makes sense]

**判断信心**
- high|medium|low
- because: [brief reason]

**关键前提**
- [assumption 1]
- [assumption 2]

**重点风险 / 反证信号**
- [risk or disconfirming signal 1]
- [risk or disconfirming signal 2]

**下一步动作**
- [action 1]
- [action 2]
- [action 3]

**建议更新的分析资产**
- [artifact type] -> new|update|refresh|supersede
```
```

## 3. Use by task type

### Company analysis
Close with:
- whether the company is attractive, vulnerable, or worth deeper tracking
- which asset should be refreshed next: company card, competitor matrix, or thesis card

### Competitor analysis
Close with:
- who appears advantaged and why
- where the focal company still has room to differentiate
- whether the competitor matrix and key competitor cards should be refreshed

### Industry research
Close with:
- whether the market is attractive, crowded, or structurally deteriorating
- whether the industry card or market map needs refresh

### Business model breakdown
Close with:
- whether the model is durable, fragile, or conditionally attractive
- which assumptions most need validation
- whether the company card and thesis card should be updated

### Operating diagnosis
Close with:
- the likely root cause ranking
- the highest-leverage no-regret actions
- whether the risk register and decision log should be updated

### Growth prioritization
Close with:
- the top 1 to 3 opportunity wedges
- what to test first
- whether the growth map and thesis card should be updated

### Strategic investment screening
Close with:
- go / no-go / watchlist / diligence-more recommendation
- what would upgrade or kill the thesis
- whether the memo, thesis card, risk register, and decision log require version updates

## 4. Recommendation language

Choose recommendation language that matches confidence:
- high confidence -> recommend
- medium confidence -> recommend conditionally / proceed with diligence
- low confidence -> do not recommend yet / monitor pending evidence

Avoid pretending to certainty. It is better to recommend a gated next step than to overstate conviction.

## 5. Asset update logic at closeout

At the end of the task, explicitly name the reusable assets that should change next. Use one of:
- `new`
- `update`
- `refresh`
- `supersede`
- `archive`
- `no change`

Example:

```markdown
**建议更新的分析资产**
- company card -> refresh
- competitor matrix -> no change
- thesis card -> new
- risk register -> update
```

## 6. Save-ready decision closeout block

When durable storage is unavailable but the closeout should be reused later, append this block:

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
    - artifact_type: "company_card"
      action: "refresh"
      note: ""
  next_review_date: "YYYY-MM-DD"
```

## 7. Strong-closeout checklist

Before finishing a substantial task, check:
- did the answer state what to do, not just what is true?
- did it say what evidence could change the view?
- did it identify the next highest-value research action?
- did it identify which reusable assets should now be created or updated?
- did it calibrate confidence rather than force certainty?
