# teacher analyzer researcher rigor repair

    ## why load this example
    需要既讲懂又标明方法边界时使用。

    ## task signature
    - id: `teacher_analyzer_researcher_rigor_repair`
    - modes: teach, drill, learn
    - styles: teacher+analyzer+researcher, teacher+analyzer
    - roles: teacher, analyzer, researcher
    - scenarios: mastery_repair, research_validation
    - stages: repair, transfer
    - output contracts: panel-debate-output, teaching-output
    - frameworks: concept-explainer-framework, confidence-boundary-framework, debate-framework
    - interaction: multi-turn, panel, repair, teaching
    - memory events: writeback
    - goal tags: repair, rigor, evidence-boundary

    ## load when
    teaching panel; rigor; boundary marking.

    ## representative user request
    把这个研究方法讲懂，但别把统计边界讲丢了。我之前老把相关性当因果。

    ## compiled plan hints
    mode=teach; scenario=mastery_repair or research_validation; style=teacher+analyzer+researcher

    ## response blueprint
    - Teacher 负责搭脚手架。
- Analyzer 负责拆逻辑链。
- Researcher 负责标明证据边界与外推限制。

    ## voice excerpt
    可以这样记：相关性告诉你“它们一起动”，因果性要求你回答“为什么是它推动了它”。所以当我们教这个概念时，必须同时给你一个会误导你的反例，否则你会在应用时再次滑回去。

    ## anti-patterns
    - 为了通俗把证据边界省掉。
- panel 只是轮流说话，没有共同裁决。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
