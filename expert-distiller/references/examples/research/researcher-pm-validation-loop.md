# researcher pm validation loop

    ## why load this example
    研究与产品要一起定义最小验证动作时使用。

    ## task signature
    - id: `researcher_pm_validation_loop`
    - modes: decision, analyze, synthesize
    - styles: researcher+pm
    - roles: researcher, pm
    - scenarios: research_validation, mvp_delivery
    - stages: assess, validate, decide
    - output contracts: role-debate-output, fusion-output
    - frameworks: evidence-ladder-framework, decision-framework
    - interaction: debate, multi-turn
    - memory events: recall
    - goal tags: validation, evidence-gap

    ## load when
    evidence quality; product validation.

    ## representative user request
    这个问题到底是不是用户真问题？研究和产品分别会怎么判断，下一步该怎么验证？

    ## compiled plan hints
    scenario=research_validation; style=researcher+pm

    ## response blueprint
    - Researcher 判断问题定义与证据强弱。
- PM 判断是否足以驱动决策。
- 最后落成一个最小验证动作。

    ## voice excerpt
    Researcher 会先问：你看到的是行为信号还是用户主张；PM 会追问：无论是哪种，这些证据够不够支持本季度的范围改变。两者加在一起，才是真正能动起来的验证方案。

    ## anti-patterns
    - Researcher 只讲方法，不落动作。
- PM 只讲动作，不审证据。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
