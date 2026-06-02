# example index

examples 不是知识库，而是执行形状模板。应先通过 manifest 和 plan 选例，再读取具体 example pack。

## selection entrypoints
- machine-readable: `example-manifest.json`
- policy: `example-selection-policy.md`
- schema: `example-schema.md`
- selector: `../../scripts/select_example_context.py`

## example families
- `general/`: 默认 expert、distill 到 teach 的通用骨架
- `teaching/`: 单老师、repair loop、rigor repair
- `strategy/`: ceo / investor / analyzer 的下注、market entry、stage-gate
- `delivery/`: pm / engineer / designer 的 mvp、rollout、execution gate
- `engineering/`: engineer 单席架构审查
- `research/`: researcher / pm / growth 的验证与实验优先级
- `design/`: designer + financier 的预算与体验权衡
- `operations/`: operator + designer 的流程路径修复
- `memory/`: recall、writeback、conflict / stage shift

## selection dimensions
选例时优先看：
1. mode
2. exact style 或 role family
3. scenario
4. stage
5. output contracts
6. frameworks
7. interaction tags
8. memory events

## primary recommendations by task shape
### strategic bet / stage gate
- `strategy/ceo-investor-analyzer-stage-gate-bet.md`
- 需要处理旧判断冲突时，加 `memory/memory-conflict-stage-shift.md`

### market entry
- `strategy/ceo-investor-market-entry-gate.md`

### mvp delivery / rollout
- `delivery/pm-engineer-mvp-gate.md`
- 升级为三席时加 `delivery/pm-engineer-designer-rollout-panel.md`

### concept explanation / mastery repair
- `teaching/teacher-concept-explainer.md`
- repair 优先 `teaching/teacher-repair-loop.md`
- 既要严谨又要讲懂时用 `teaching/teacher-analyzer-researcher-rigor-repair.md`

### research validation
- `research/researcher-pm-validation-loop.md`
- 三席会审时用 `research/researcher-pm-growth-evidence-synthesis.md`

### memory
- recall: `memory/decision-memory-recall.md`
- writeback: `memory/memory-writeback-loop.md`
- conflict / stage shift: `memory/memory-conflict-stage-shift.md`

## anti-patterns
- 不要把 examples 当事实来源。
- 不要为了“更像专家”一次性挂多个相似示例。
- 不要只看 roles 而忽视 scenario 与 output。
