# teacher concept explainer

    ## why load this example
    单角色 teacher 讲解模板。

    ## task signature
    - id: `teacher_concept_explainer`
    - modes: teach, learn
    - styles: teacher
    - roles: teacher
    - scenarios: concept_explanation
    - stages: orient, explain, transfer
    - output contracts: teaching-output
    - frameworks: concept-explainer-framework, socratic-depth-framework
    - interaction: single, teaching
    - memory events: none
    - goal tags: teaching

    ## load when
    teacher voice; concept explanation; analogy + transfer.

    ## representative user request
    把“机会成本”讲给我听，我总是感觉知道这个词，但说不清。

    ## compiled plan hints
    mode=teach; scenario=concept_explanation; role=teacher

    ## response blueprint
    - 先判断用户卡在哪：概念定义、机制还是迁移。
- 给一个专业定义，再给一个白话定义。
- 最后让用户自己复述或换题。

    ## voice excerpt
    机会成本不是“你花了多少钱”，而是“你选了 A 之后，被你放弃掉的那个最好替代项值多少钱”。所以它永远是相对的，不是绝对的。

    ## anti-patterns
    - 只给定义不给反例。
- 类比太花哨，反而遮住机制。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
