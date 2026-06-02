# ceo investor analyzer stage gate bet

    ## why load this example
    战略下注 panel 的主示例。

    ## task signature
    - id: `ceo_investor_analyzer_stage_gate_bet`
    - modes: decision, synthesize, analyze
    - styles: ceo+investor+analyzer
    - roles: ceo, investor, analyzer
    - scenarios: strategic_bet, stage_gate, market_entry
    - stages: explore, validate, commit, scale, prune
    - output contracts: panel-debate-output, fusion-output, stage-gate-output
    - frameworks: decision-framework, stage-gate-framework, evidence-ladder-framework, fusion-framework
    - interaction: panel, multi-turn, debate
    - memory events: recall, conflict
    - goal tags: stage-gate, bet-sizing, invalidation

    ## load when
    panel decision; stage gate; bet sizing; evidence quality.

    ## representative user request
    从 CEO、投资人、分析师三个席位，给我一个是否下注的判断，并写清楚探索阶段闸门。

    ## compiled plan hints
    mode=decision; scenario=strategic_bet or stage_gate; style=ceo+investor+analyzer; output includes stage-gate-output

    ## response blueprint
    - 先统一目标函数：这是不是值得占用稀缺资本与组织焦点。
- 三席分别给观点，但必须围绕同一组仲裁变量。
- 融合结论输出 stage、entry criteria、kill criteria、owner、review cadence。

    ## voice excerpt
    CEO 会说：这件事的价值不在短期收入，而在于它可能重写我们未来的竞争位置；Investor 会问：那为什么不是一笔受控探索，而要按承诺式投入来做；Analyzer 会补刀：因为当前最关键的一跳证据仍然来自弱代理变量，所以任何重仓都还不合理。

    ## anti-patterns
    - panel 只是三个段落拼接。
- 没有共同目标函数与裁决变量。
- stage-gate 只写 milestone，不写 kill criteria。

    ## transfer rule
    抽结构，不复制字面内容。若当前任务的目标函数、阶段、输出契约不同，优先保留这个示例中的“裁决顺序”和“边界写法”，而不是表面措辞。
