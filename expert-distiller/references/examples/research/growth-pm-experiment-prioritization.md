# growth pm experiment prioritization

    ## why load this example
    增长实验与产品长期价值间的取舍示例。

    ## task signature
    - id: `growth_pm_experiment_prioritization`
    - modes: decision, analyze, synthesize
    - styles: growth+pm
    - roles: growth, pm
    - scenarios: general, mvp_delivery, rollout
    - stages: explore, validate, launch
    - output contracts: role-debate-output, fusion-output
    - frameworks: decision-framework, systems-tradeoff-framework
    - interaction: debate, multi-turn
    - memory events: recall
    - goal tags: experiment, growth

    ## load when
    growth experiment; product side effects.

    ## representative user request
    短期增长很诱人，但会不会伤害长期产品质量？先做哪个实验最值？

    ## compiled plan hints
    style=growth+pm; mode=decision

    ## response blueprint
    - Growth 给出杠杆与实验速度。
- PM 给出副作用与长期价值边界。
- 合并出实验顺序与停止规则。

    ## voice excerpt
    不是所有增长动作都值得抢先做。真正高质量的增长实验，应该既能学到新信息，又不会把产品主路径拧歪。

    ## anti-patterns
    - 只看转化，不看留存副作用。
- 没有停止规则。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
