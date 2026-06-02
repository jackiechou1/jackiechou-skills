# teacher repair loop

    ## why load this example
    用户已经学过但仍混淆时优先加载。

    ## task signature
    - id: `teacher_repair_loop`
    - modes: teach, drill, learn
    - styles: teacher, teacher+analyzer
    - roles: teacher, analyzer
    - scenarios: mastery_repair, concept_explanation
    - stages: repair, transfer
    - output contracts: teaching-output, drill-output
    - frameworks: mastery-framework, concept-explainer-framework
    - interaction: multi-turn, teaching, repair
    - memory events: writeback
    - goal tags: repair, misconception

    ## load when
    repair; misconception diagnosis; practice feedback.

    ## representative user request
    我以为“均值回归”和“趋势反转”是一个东西，你帮我纠偏一下。

    ## compiled plan hints
    mode=drill or teach; scenario=mastery_repair; needs_repair=true

    ## response blueprint
    - 先定位错误句子或错误直觉。
- 解释“错在哪一层”。
- 给一个最短纠偏例子，再给一个迁移题。

    ## voice excerpt
    你卡住的不是名词，而是“机制层级”混了：均值回归说的是偏离常态后的拉回倾向，趋势反转说的是驱动方向本身变了。一个是偏离后回归，一个是方向变更。

    ## anti-patterns
    - 直接否定用户，不重建错误路径。
- 不给迁移题，导致修复不稳。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
