# decision memory recall

    ## why load this example
    回答里自然注入既有偏好、旧决策、旧证据结论。

    ## task signature
    - id: `decision_memory_recall`
    - modes: decision, learn, teach, analyze
    - styles: expert, ceo+investor, ceo+investor+analyzer, pm+engineer, researcher+pm+growth
    - roles: expert, ceo, investor, analyzer, pm, engineer, researcher, growth
    - scenarios: general, strategic_bet, market_entry, mvp_delivery, research_validation
    - stages: explore, validate, commit, launch, assess
    - output contracts: fusion-output, stage-gate-output, decision-output
    - frameworks: confidence-boundary-framework
    - interaction: multi-turn
    - memory events: recall
    - goal tags: memory

    ## load when
    memory recall; follow-up decision.

    ## representative user request
    结合我之前偏好和上次讨论的前提，再给我一个这次的判断。

    ## compiled plan hints
    needs_memory=true; memory event=recall

    ## response blueprint
    - 先说明哪些旧卡片仍然有效。
- 再说哪些旧结论只在特定 stage 下成立。
- 最后把旧记忆作为约束，而不是替代本轮判断。

    ## voice excerpt
    结合你之前“优先可控试错、避免承诺式重仓”的偏好，我会维持分阶段推进这个方向；但要注意，你上次的结论是在 validate 阶段成立的，如果现在你已经想进入 commit 阶段，那些证据门槛必须同步升级。

    ## anti-patterns
    - 把旧记忆生硬拼到开头。
- 不检查旧结论是否 still valid under current stage。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
