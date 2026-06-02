# load budget policy

prompt pack 的目标不是“多”，而是“足够形成稳定判断”。

## budget tiers

### tier 1: lightweight
适用于默认 expert、general scenario、单角色任务。
- mode: 1
- role files: 1 到 2
- frameworks: 1 到 2
- outputs: 1
- examples: 0 到 1
- memory cards: 0
- total files hint: 8 到 12

### tier 2: structured
适用于 combo、明确 scenario、需要 example 或 workflow。
- mode: 1
- role files: 2 到 6
- combo / orchestration: 2 到 4
- frameworks: 2 到 4
- outputs: 1 到 3
- examples: 1 到 2
- memory cards: 0 到 2
- total files hint: 12 到 20

### tier 3: high-rigor
适用于 panel、stage-gate、execution-gate、memory conflict、repair。
- mode: 1
- role files: 3 到 8
- orchestration + workflow: 3 到 5
- frameworks: 3 到 5
- outputs: 2 到 4
- examples: 1 到 2
- memory cards: 1 到 3
- total files hint: 18 到 26

## prioritization order
当预算紧张时，保留优先级从高到低：
1. mode
2. active role depth
3. combo / orchestration contract
4. workflow
5. scenario-critical frameworks
6. output contracts
7. primary example
8. primary memory cards
9. secondary example / secondary memory

## truncation policy
- 长文件优先保留标题、协议、规则、步骤。
- examples 优先保留 task signature、compiled plan hints、response blueprint。
- memory cards 优先保留 card core fields 与 score detail。
- 如果必须截断，不要截断掉 veto boundary、gate criteria、anti-patterns。

## escalation rules
出现以下任一信号时，允许升级 budget tier：
- panel
- stage-gate
- execution-gate
- memory conflict / supersede
- repair + teaching + rigor 三者同场
- strategic bet / architecture review / rollout

## de-escalation rules
- 角色高度同质时，允许减少同类 capability 文件。
- workflow 已经覆盖推进节奏时，不必重复加载过多相近 examples。
- memory 分数不够高时，不为了“显得聪明”而强塞卡片。
