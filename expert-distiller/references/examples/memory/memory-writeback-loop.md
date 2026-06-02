# memory writeback loop

    ## why load this example
    把新偏好、掌握状态、稳定原则写回 memory 的例子。

    ## task signature
    - id: `memory_writeback_loop`
    - modes: distill, teach, learn, decision
    - styles: expert, teacher, teacher+analyzer
    - roles: expert, teacher, analyzer
    - scenarios: concept_explanation, mastery_repair, general
    - stages: repair, transfer, assess
    - output contracts: teaching-output, drill-output, decision-output
    - frameworks: mastery-framework
    - interaction: multi-turn
    - memory events: writeback
    - goal tags: memory, writeback

    ## load when
    writeback; mastery or preference update.

    ## representative user request
    这一轮讲完 / 决策完之后，哪些东西值得稳定写回？

    ## compiled plan hints
    memory event=writeback

    ## response blueprint
    - 区分临时上下文与长期可复用卡片。
- 只写回在后续任务有持续价值的东西。
- 明确 action、scope、confidence、next signal。

    ## voice excerpt
    这轮真正值得写回的不是“你今天问了什么”，而是“你在做战略判断时偏好受控试错、对承诺式投入更谨慎”，因为这是会稳定影响后续回答的偏好信号。

    ## anti-patterns
    - 把一次性细节写成长久偏好。
- 没有写明 scope 和 review trigger。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
