# researcher pm growth evidence synthesis

    ## why load this example
    研究、产品、增长联合定义验证顺序。

    ## task signature
    - id: `researcher_pm_growth_evidence_synthesis`
    - modes: decision, analyze, synthesize
    - styles: researcher+pm+growth
    - roles: researcher, pm, growth
    - scenarios: research_validation, mvp_delivery
    - stages: explore, validate, launch
    - output contracts: panel-debate-output, fusion-output
    - frameworks: evidence-ladder-framework, decision-framework, fusion-framework
    - interaction: panel, multi-turn, debate
    - memory events: recall
    - goal tags: experiment, evidence-gap, growth

    ## load when
    evidence + product + growth; panel synthesis.

    ## representative user request
    研究、产品、增长一起看，这个方向先验证什么，什么结果值得放大？

    ## compiled plan hints
    style=researcher+pm+growth; mode=decision or synthesize

    ## response blueprint
    - Researcher 先给证据等级。
- PM 判断是不是值得进入 roadmap。
- Growth 给出最快学习信号与副作用控制。

    ## voice excerpt
    如果没有 Researcher，这个讨论会太快进入动作；如果没有 Growth，它又会停留在“知道得更多”但没有学习速度；如果没有 PM，就会缺少产品价值与资源排序的锚点。

    ## anti-patterns
    - panel 没有共同的实验优先级。
- 只讲证据，不讲放大条件。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
