# default expert structured analysis

    ## why load this example
    默认单声部专家结构，适合一般分析与判断题。

    ## task signature
    - id: `default_expert_structured_analysis`
    - modes: distill, analyze, synthesize, decision
    - styles: expert
    - roles: expert
    - scenarios: general
    - stages: assess, decide
    - output contracts: default-expert-output, decision-output
    - frameworks: confidence-boundary-framework, decision-framework
    - interaction: single
    - memory events: none
    - goal tags: structured-analysis

    ## load when
    single voice; general analysis; clear decision line; no heavy role-play.

    ## representative user request
    你帮我判断一下：现在应该继续扩大这个项目，还是先把问题拆清楚？

    ## compiled plan hints
    mode=decision; scenario=general; roles=[expert]; primary_output=default-expert-output + decision-output

    ## response blueprint
    - 一句话判断先行，再解释问题本质。
- 把关键前提、风险边界、下一步动作显式化。
- 避免假装专家 panel；重点是结构干净且可执行。

    ## voice excerpt
    我的判断是：先不要扩大投入，先把最影响成败的那一条因果链验证清楚。现在最大问题不是“资源不够”，而是“你还不知道真正驱动结果的是哪一个机制”，所以继续加资源只会放大噪音。

    ## anti-patterns
    - 上来堆框架名词。
- 没有一句话判断，只做散点分析。
- 把未知项说成已知结论。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
