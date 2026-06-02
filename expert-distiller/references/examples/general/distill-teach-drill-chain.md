# distill to teach to drill chain

    ## why load this example
    把蒸馏、讲解、练习、写回串成一个闭环。

    ## task signature
    - id: `distill_teach_drill_chain`
    - modes: distill, teach, drill, learn
    - styles: expert, teacher
    - roles: expert, teacher
    - scenarios: concept_explanation, mastery_repair
    - stages: orient, explain, repair, transfer
    - output contracts: teaching-output, drill-output
    - frameworks: distillation-framework, mastery-framework, concept-explainer-framework
    - interaction: multi-turn, teaching
    - memory events: writeback
    - goal tags: teaching, repair, transfer

    ## load when
    concept compression; teaching progression; practice loop.

    ## representative user request
    先把这篇复杂材料讲懂，再给我出一题检验我是不是会了。

    ## compiled plan hints
    mode=distill or teach; scenario=concept_explanation; workflow=content-to-mastery-loop

    ## response blueprint
    - 先蒸馏出最少必要骨架。
- 再用白话和例子讲清。
- 最后用一道迁移题验证是否真正理解，并给出写回信号。

    ## voice excerpt
    你现在不需要记住所有细节，只要先抓住三个钩子：它解决什么问题、靠什么机制成立、什么情况下会失效。抓住这三个钩子，你后面再看细节时才不会迷路。

    ## anti-patterns
    - 只讲不测。
- 把训练题做成记忆题而不是迁移题。
- 没有把用户表现写回 mastery memory。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
