# designer financier priority tradeoff

    ## why load this example
    体验收益与预算约束的双角色例子。

    ## task signature
    - id: `designer_financier_priority_tradeoff`
    - modes: decision, analyze, synthesize
    - styles: designer+financier
    - roles: designer, financier
    - scenarios: general, portfolio_reallocation
    - stages: assess, decide, prune
    - output contracts: role-debate-output, fusion-output
    - frameworks: systems-tradeoff-framework, decision-framework
    - interaction: debate
    - memory events: none
    - goal tags: tradeoff, budget

    ## load when
    experience investment; budget discipline.

    ## representative user request
    这个体验优化值不值得投？如果预算有限，应该先投哪一类改动？

    ## compiled plan hints
    style=designer+financier; mode=decision

    ## response blueprint
    - Designer 给出关键路径体验收益。
- Financier 评估成本、回报滞后与可分阶段投资性。
- 最终输出优先级与预算边界。

    ## voice excerpt
    真正值得投的体验改动，不是“更漂亮”，而是“能不能改变关键路径上的行为完成率”。如果不能影响行为，预算优先级就不该太高。

    ## anti-patterns
    - Designer 只讲审美。
- Financier 只看短期 ROI。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
