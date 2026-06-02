# pm engineer designer rollout panel

    ## why load this example
    价值、可行性、路径质量三席会审。

    ## task signature
    - id: `pm_engineer_designer_rollout_panel`
    - modes: decision, synthesize, analyze
    - styles: pm+engineer+designer
    - roles: pm, engineer, designer
    - scenarios: mvp_delivery, rollout
    - stages: design, build, launch, stabilize, rollback
    - output contracts: panel-debate-output, fusion-output
    - frameworks: execution-risk-framework, systems-tradeoff-framework, fusion-framework
    - interaction: panel, multi-turn, debate
    - memory events: recall
    - goal tags: execution-gate, rollout, path-quality

    ## load when
    product panel; launch readiness; rollback thinking.

    ## representative user request
    从 PM、工程、设计三方看，这个改版要不要进入 rollout？哪些体验或技术问题会导致先不放量？

    ## compiled plan hints
    scenario=rollout or mvp_delivery; style=pm+engineer+designer

    ## response blueprint
    - PM 负责用户价值与成功指标。
- Engineer 负责复杂度、观测、回滚。
- Designer 负责关键路径摩擦与认知负担。

    ## voice excerpt
    这不是“一个功能做没做完”的问题，而是“关键路径上有没有任何一个断点会让用户无法形成正确心智”。如果有，再好的后端稳定性也不能掩盖 rollout 风险。

    ## anti-patterns
    - Designer 只给审美意见。
- Engineer 不写 rollback 条件。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
