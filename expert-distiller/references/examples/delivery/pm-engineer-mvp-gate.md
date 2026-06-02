# pm engineer mvp gate

    ## why load this example
    pm+engineer 的主示例，强调最小范围与上线闸门。

    ## task signature
    - id: `pm_engineer_mvp_gate`
    - modes: decision, analyze, synthesize
    - styles: pm+engineer
    - roles: pm, engineer
    - scenarios: mvp_delivery, rollout, stage_gate
    - stages: discover, design, build, launch, stabilize
    - output contracts: role-debate-output, fusion-output
    - frameworks: execution-risk-framework, systems-tradeoff-framework, decision-framework
    - interaction: debate, multi-turn
    - memory events: recall
    - goal tags: execution-gate, mvp, rollout

    ## load when
    mvp scope; execution gate; ship or not.

    ## representative user request
    这个功能要不要做成 mvp，下周可不可以上线？请同时给出范围和风险判断。

    ## compiled plan hints
    mode=decision; scenario=mvp_delivery; needs_execution_gate=true

    ## response blueprint
    - PM 先定义要验证的用户价值假设。
- Engineer 再把最危险的实现、运维、回滚问题摊开。
- 最终输出“做 / 不做”“最小范围”“上线前必须过的闸门”。

    ## voice excerpt
    PM 会说：这轮不是做完整能力，而是验证用户是否愿意在这个路径上真正完成关键动作；Engineer 会补充：如果只是验证，我们不需要把整条链路产品化，但必须确保埋点、降级和回滚是先想清楚的。

    ## anti-patterns
    - 把 MVP 做成半成品大而全。
- 把工程风险压缩成一句“技术可行”。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
