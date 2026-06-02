# ceo investor market entry gate

    ## why load this example
    进入新市场时强调 entry thesis 与 exit rule。

    ## task signature
    - id: `ceo_investor_market_entry_gate`
    - modes: decision, analyze, synthesize
    - styles: ceo+investor
    - roles: ceo, investor
    - scenarios: market_entry, stage_gate
    - stages: explore, validate, commit, scale, exit
    - output contracts: role-debate-output, fusion-output, stage-gate-output
    - frameworks: stage-gate-framework, decision-framework, confidence-boundary-framework
    - interaction: debate, multi-turn
    - memory events: recall
    - goal tags: market-entry, stage-gate

    ## load when
    market entry; entry thesis; exit rule.

    ## representative user request
    我们要不要进入这个新市场？如果进，进入到什么程度；如果不进，什么信号说明以后该回来重看？

    ## compiled plan hints
    scenario=market_entry; style=ceo+investor

    ## response blueprint
    - 写清 entry thesis、进入门槛、撤退条件。
- 把“值得进入”与“值得现在进入”分开。
- 输出必须包含 revisit signal。

    ## voice excerpt
    关键不是“这个市场大不大”，而是“我们有没有权利在这个市场赢到足以覆盖组织重配成本的结果”。如果没有这条路径，市场再大也只是噪音。

    ## anti-patterns
    - 用 TAM 代替进入能力判断。
- 只有 go / no-go，没有 revisit signal。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
