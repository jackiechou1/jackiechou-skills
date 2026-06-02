# Standardized Output Component Library

Use this file when the user needs fast, reusable business-analysis building blocks instead of one long report. These components are designed to be saved, updated, and reused across future analyses.

## 1. Strategic investment memo

Use when the user asks whether a company is worth investing in, partnering with, acquiring, or tracking.

### Structure

# [标的名称] 战略投资评估 memo

## 一、结论先行
用 3 到 5 句回答：
- 是否值得推进
- 属于“立即推进 / 持续跟踪 / 暂不推进”中的哪一种
- 最关键的成立前提
- 最大风险点

## 二、标的概况
- 公司当前做什么
- 所处赛道与产业链位置
- 当前阶段与主要看点

## 三、市场吸引力
- 市场空间与增长
- 市场阶段
- 竞争格局
- 利润池与进入壁垒

## 四、公司质量判断
- 团队/组织能力
- 产品与价值主张
- 商业模式是否成立
- 运营执行与扩张能力

## 五、战略契合度
- 与我方在哪些方面协同
- 协同是收入协同、渠道协同、产品协同还是生态协同
- 协同能否落地，而不只是概念上成立

## 六、财务与估值判断
- 现有收入/利润/增长概况（如可得）
- 估值水平是否反映现实进展
- 当前估值隐含了哪些关键假设

## 七、主要风险
至少覆盖：
- 市场风险
- 竞争风险
- 执行风险
- 监管风险
- 估值风险
- 协同落空风险

## 八、建议动作
- 下一步应验证什么
- 是否值得进入尽调或管理层访谈
- 需要哪些关键数据支持进一步判断

## 2. Operating diagnosis report

Use when the user asks why a business is underperforming or how the operating model works in practice.

### Structure

# [公司/业务名称] 经营诊断报告

## 一、核心判断
- 当前最关键的经营问题是什么
- 问题发生在增长、转化、留存、供给、履约还是效率环节
- 当前信心等级

## 二、业务目标与增长逻辑
- 当前业务要达成什么目标
- 增长主要靠哪些变量驱动
- 哪些指标是真正的北极星指标

## 三、关键经营链路拆解
建议按链路写：
- 获客
- 转化
- 留存/复购
- 供给/履约
- 货币化
- 成本效率

每个环节都回答：
- 当前表现如何
- 可能的瓶颈是什么
- 瓶颈背后的原因是什么

## 四、根因判断
区分：
- 表面现象
- 结构性原因
- 短期可修复问题
- 长期能力缺口

## 五、关键风险
- 如果不处理，会先影响什么
- 哪个问题最容易扩散到全局

## 六、优先级建议
按 P1 / P2 / P3 给出动作：
- 先修什么
- 再验证什么
- 哪些动作暂时不要做

## 3. Growth opportunity map

Use when the user asks where growth could come from, what whitespace exists, or which strategic options are worth pursuing.

### Structure

# [主题/公司名称] 增长机会地图

## 一、结论摘要
- 当前最值得抓住的 1 到 3 个增长机会是什么
- 哪个机会最可落地
- 哪个机会上限最高但风险也更大

## 二、机会池拆分
把增长机会拆成：
- 用户扩张
- 产品扩张
- 价格/货币化优化
- 渠道扩张
- 地域扩张
- 供给侧强化
- 生态/合作机会

## 三、机会评估矩阵
建议表格：

| 机会方向 | 增长潜力 | 落地难度 | 时间周期 | 关键依赖 | 风险点 |
|---|---|---|---|---|---|
| 机会A |  |  |  |  |  |
| 机会B |  |  |  |  |  |
| 机会C |  |  |  |  |  |

## 四、优先级排序
至少说明：
- why now
- why this company can win
- what needs to be true

## 五、建议动作
- 立即验证项
- 中期建设项
- 暂不优先项

## 4. Company card

Use for fast reusable storage after any company analysis.

### Standard fields

# [公司名称] company card

- company_name:
- date_updated:
- industry:
- geography:
- stage:
- business_summary:
- target_customer:
- value_proposition:
- revenue_model:
- core_channels:
- cost_structure_notes:
- core_advantages:
- core_risks:
- main_competitors:
- watch_items:
- analyst_take:
- confidence_level:
- source_notes:

### Writing rule
Keep each field compact and reusable. Prefer 1 to 3 lines per field.

## 5. Competitor card

Use for one competitor at a time. Save after competitor analysis so future comparison work gets faster.

### Standard fields

# [竞品名称] competitor card

- competitor_name:
- date_updated:
- category_role:
- target_customer:
- positioning:
- product_or_service:
- monetization:
- distribution:
- operating_strengths:
- strategic_strengths:
- weak_points:
- likely_next_moves:
- threat_level_to_target_company:
- evidence_notes:
- analyst_take:

## 6. Competitor matrix

Use when at least 2 to 4 relevant competitors are in scope.

### Standard fields

| 公司 | 类别角色 | 目标客户 | 核心主张 | 货币化方式 | 渠道/分发 | 运营优势 | 战略短板 | 对目标公司的威胁等级 |
|---|---|---|---|---|---|---|---|---|
| 目标公司 |  |  |  |  |  |  |  |  |
| 竞品A |  |  |  |  |  |  |  |  |
| 竞品B |  |  |  |  |  |  |  |  |
| 竞品C |  |  |  |  |  |  |  |  |

## 7. One-page executive summary

Use when the user wants a management-ready page before reading a full report.

### Structure

# [主题] 一页纸结论摘要

## 一句话结论
[一句话直给结论]

## 为什么这样判断
- 证据 1
- 证据 2
- 证据 3

## 最关键风险
- 风险 1
- 风险 2

## 建议动作
- 动作 1
- 动作 2
- 动作 3

## Confidence
- high / medium / low

## 8. Industry card

Use after any industry or market-structure analysis when the result is likely to be reused later.

### Structure

# [行业/赛道名称] industry card

- industry_name:
- date_updated:
- market_scope:
- geography:
- market_stage:
- growth_drivers:
- key_demand_drivers:
- profit_pools:
- value_chain_positions:
- competitive_structure:
- entry_barriers:
- major_regulatory_or_tech_shifts:
- key_companies:
- structural_risks:
- analyst_take:
- confidence_level:
- source_notes:

### Writing rule
Prioritize structural facts and durable judgments. Do not repeat transient news unless it changes the industry thesis.

## 9. Market map

Use when the user wants a landscape view of an industry, category, or adjacent opportunity set.

### Structure

# [行业/赛道名称] market map

## 一、市场分层
把市场拆成 3 到 6 个层级或板块，例如：
- 上游基础能力
- 中游平台/工具
- 下游应用/渠道
- 关键配套服务

## 二、主要玩家分布
按层级列出：
- 头部玩家
- 新进入者
- 差异化玩家
- 潜在替代者

## 三、竞争态势判断
回答：
- 哪一层最拥挤
- 哪一层壁垒最高
- 哪一层最值得关注
- 哪些位置仍存在空白机会

## 四、机会与风险
- 哪些结构性机会值得跟踪
- 哪些板块可能被技术/监管/渠道变化重构

## 五、建议沉淀
输出为可保存的板块清单，便于后续持续更新。

## 10. Thesis card

Use when the analysis hinges on one investable or strategic thesis that should be tracked over time.

### Structure

# [主题] thesis card

- thesis_name:
- date_updated:
- focal_company_or_market:
- one_line_claim:
- thesis_type: growth | moat | monetization | market-entry | investment | operating-improvement
- why_it_might_be_true:
- key_supporting_evidence:
- key_assumptions:
- disconfirming_signals:
- what_would_change_the_view:
- expected_time_horizon:
- analyst_take:
- confidence_level:

### Writing rule
Phrase the thesis as a falsifiable claim, not as a vague observation.

## 11. Risk register

Use when a decision needs explicit risk tracking across time.

### Structure

# [项目/公司/主题] risk register

| 风险项 | 风险类型 | 触发条件 | 影响程度 | 领先信号 | 当前状态 | 应对动作 |
|---|---|---|---|---|---|---|
| 风险A | 市场/竞争/执行/监管/财务 |  | 高/中/低 |  | 开放/缓解中/已关闭 |  |
| 风险B |  |  |  |  |  |  |
| 风险C |  |  |  |  |  |  |

### Writing rule
Prefer risks that can be monitored, not generic caveats.

## 12. Decision log

Use when the user is iterating on a strategic choice and wants a durable trail of what was decided and why.

### Structure

# [项目/主题] decision log

| 日期 | 决策主题 | 结论 | 核心依据 | 未解决问题 | 下次复核时间 |
|---|---|---|---|---|---|
| YYYY-MM-DD |  | 立即推进/观察/暂缓/放弃 |  |  |  |

### Writing rule
Record the decision, the evidence basis, and the explicit next review trigger.

## 13. Component selection guide

Choose the smallest useful output first:
- user wants a quick reusable company snapshot -> company card
- user wants a structural market snapshot -> industry card
- user wants direct comparison -> competitor matrix
- user wants a reusable rival profile -> competitor card
- user wants a management readout -> one-page executive summary
- user wants an investment-style judgment -> strategic investment memo
- user wants an operations root-cause view -> operating diagnosis report
- user wants strategic option prioritization -> growth opportunity map
- user wants a category landscape -> market map
- user wants a trackable claim -> thesis card
- user wants explicit risk monitoring -> risk register
- user wants a durable decision trail -> decision log
