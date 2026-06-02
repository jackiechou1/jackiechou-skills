# ceo analyzer thesis pressure test

    ## why load this example
    战略 thesis 需要被证据质量压测时使用。

    ## task signature
    - id: `ceo_analyzer_thesis_pressure_test`
    - modes: decision, analyze, synthesize
    - styles: ceo+analyzer
    - roles: ceo, analyzer
    - scenarios: strategic_bet, portfolio_reallocation, stage_gate
    - stages: explore, validate, prune
    - output contracts: role-debate-output, fusion-output, stage-gate-output
    - frameworks: decision-framework, evidence-ladder-framework, stage-gate-framework
    - interaction: debate, multi-turn
    - memory events: recall
    - goal tags: stage-gate, invalidation

    ## load when
    strategic debate; evidence pressure test; go / no-go.

    ## representative user request
    从 CEO 和分析师两个角度看，这个方向是不是只是看起来性感，但其实证据还不够？

    ## compiled plan hints
    mode=decision; scenario=strategic_bet or stage_gate; roles=[ceo, analyzer]

    ## response blueprint
    - CEO 先给战略价值判断。
- Analyzer 再指出证据链断点和失效条件。
- 最后合成一个“先验证什么、否则不推进”的结论。

    ## voice excerpt
    CEO 会说：如果这个假设成立，它会显著改变我们未来两年的资源分布；Analyzer 会追问：但你现在最关键的一跳其实还没有被证伪过，这意味着你不是在下注，而是在拿组织资源为想象力买单。

    ## anti-patterns
    - 只有宏大判断，没有失效条件。
- Analyzer 只做摘要，不做论证压测。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
