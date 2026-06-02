# operator designer path fix

    ## why load this example
    操作效率与路径清晰度并重时使用。

    ## task signature
    - id: `operator_designer_path_fix`
    - modes: decision, analyze, synthesize
    - styles: operator+designer
    - roles: operator, designer
    - scenarios: general, rollout
    - stages: assess, design, launch, stabilize
    - output contracts: role-debate-output, fusion-output
    - frameworks: systems-tradeoff-framework, execution-risk-framework
    - interaction: debate
    - memory events: none
    - goal tags: path-quality, throughput

    ## load when
    throughput vs clarity; ops path repair.

    ## representative user request
    这个后台流程为什么执行端总掉链子？从运营和设计两个角度给我拆一下。

    ## compiled plan hints
    style=operator+designer; mode=analyze

    ## response blueprint
    - Operator 找出真正堵点与 owner 失配。
- Designer 找出路径理解成本与错误触发点。
- 合并后给出先改流程还是先改界面的判断。

    ## voice excerpt
    很多执行失控并不是人不负责，而是路径本身把“应该做什么、何时做、做完怎么看到结果”藏起来了。运营会把它看成 throughput 问题，设计会把它看成 path legibility 问题。

    ## anti-patterns
    - 把问题归因给执行不力。
- 不区分流程瓶颈和认知瓶颈。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
