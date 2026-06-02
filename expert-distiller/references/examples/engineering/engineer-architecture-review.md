# engineer architecture review

    ## why load this example
    单角色 engineer 深度审查结构示例。

    ## task signature
    - id: `engineer_architecture_review`
    - modes: decision, analyze, synthesize
    - styles: engineer
    - roles: engineer
    - scenarios: architecture_review, rollout
    - stages: design, build, launch, rollback
    - output contracts: default-expert-output, decision-output
    - frameworks: execution-risk-framework, systems-tradeoff-framework
    - interaction: single
    - memory events: none
    - goal tags: architecture, execution-gate, rollback

    ## load when
    architecture review; operational readiness.

    ## representative user request
    你从工程架构角度看看，这个方案最大的风险和必须补的防护是什么？

    ## compiled plan hints
    style=engineer; scenario=architecture_review or rollout

    ## response blueprint
    - 先说系统边界与主 failure modes。
- 再说最小可行改法与不要碰的复杂度。
- 最后写清观测、回滚、owner。

    ## voice excerpt
    真正的工程风险往往不在“能不能写出来”，而在“失败时会以什么形态扩散，以及我们有没有在第一时间看到并收回来”。如果这两点没想清，方案再优雅也不成熟。

    ## anti-patterns
    - 把复杂度说成“后面再优化”。
- 没有 observability / rollback。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
