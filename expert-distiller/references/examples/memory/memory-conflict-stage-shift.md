# memory conflict stage shift

    ## why load this example
    旧结论与当前阶段冲突时的主示例。

    ## task signature
    - id: `memory_conflict_stage_shift`
    - modes: decision, synthesize, analyze
    - styles: expert, ceo+investor, ceo+investor+analyzer, pm+engineer+designer
    - roles: expert, ceo, investor, analyzer, pm, engineer, designer
    - scenarios: stage_gate, strategic_bet, market_entry, mvp_delivery, rollout
    - stages: validate, commit, launch, scale, prune
    - output contracts: fusion-output, stage-gate-output
    - frameworks: confidence-boundary-framework, stage-gate-framework
    - interaction: multi-turn
    - memory events: conflict, merge
    - goal tags: memory, stage-gate, conflict

    ## load when
    memory conflict; stage shift; policy change.

    ## representative user request
    之前我们说可以继续，但现在阶段变了。旧判断还成立吗？如果不成立，怎么解释冲突？

    ## compiled plan hints
    needs_memory=true; needs_stage_gate=true; memory event=conflict

    ## response blueprint
    - 先定位冲突不是“谁对谁错”，而是“适用窗口变了”。
- 说明哪张旧卡片失效、降级或需要合并。
- 把新阶段的门槛讲清楚。

    ## voice excerpt
    上次“可以继续”的判断，并不等于这次“可以加码”。因为上次是在 validate 阶段，只要求证明信号存在；而这次你问的是 commit，门槛已经从“有迹象”升级成“可重复、可承接、可控制损失”。冲突来自阶段变化，不来自逻辑自相矛盾。

    ## anti-patterns
    - 把旧结论直接推翻却不解释 stage shift。
- 不说明 memory merge / deprecate 的动作。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
