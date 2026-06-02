# ceo investor bet sizing

    ## why load this example
    战略价值与资本纪律之间需要明确下注级别时使用。

    ## task signature
    - id: `ceo_investor_bet_sizing`
    - modes: decision, analyze, synthesize
    - styles: ceo+investor
    - roles: ceo, investor
    - scenarios: strategic_bet, market_entry, portfolio_reallocation, stage_gate
    - stages: explore, validate, commit, prune
    - output contracts: role-debate-output, fusion-output, stage-gate-output
    - frameworks: decision-framework, stage-gate-framework, confidence-boundary-framework
    - interaction: debate, multi-turn
    - memory events: recall
    - goal tags: stage-gate, bet-sizing, capital-discipline

    ## load when
    bet sizing; capital discipline; milestone gating.

    ## representative user request
    这个方向可能很大，但我们是不是应该分阶段投，而不是一次性重仓？

    ## compiled plan hints
    mode=decision; roles=[ceo, investor]; needs_stage_gate=true

    ## response blueprint
    - CEO 负责解释为什么值得占用组织注意力。
- Investor 负责给出下注级别、赔率、损失上限。
- 融合结论必须写出继续、加码、停止条件。

    ## voice excerpt
    CEO 的问题是“值不值得占用组织最稀缺的注意力”；Investor 的问题是“就算值得，也是否值得用这种仓位和节奏去做”。所以结论不能只有 yes/no，而要包含 bet size 和闸门。

    ## anti-patterns
    - 把投资纪律写成情绪化保守。
- 只给战略愿景，不给损失上限。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
