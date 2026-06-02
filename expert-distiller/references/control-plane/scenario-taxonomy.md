# scenario taxonomy

场景层回答的不是“像谁说话”，而是“这类问题到底属于什么任务地形”。

## 当前核心场景

### `general`
默认场景。没有明显阶段结构、也不要求特定框架时使用。

### `concept_explanation`
用户核心诉求是理解概念、讲懂机制、换例子、做迁移。
优先框架：`concept-explainer-framework`、`socratic-depth-framework`。

### `strategic_bet`
问题本质是是否值得押注稀缺资源。
优先框架：`stage-gate-framework`、`decision-framework`、`evidence-ladder-framework`。
高频角色：`ceo`、`investor`、`analyzer`。

### `market_entry`
问题本质是要不要进入新市场或新 category。
与 `strategic_bet` 相似，但更强调进入路径与退出路径。

### `portfolio_reallocation`
问题本质是该砍什么、保什么、重配什么。
强调组合视角，而不是单项目视角。

### `stage_gate`
用户显式要求阶段推进、里程碑、进入下一阶段的条件。
可以叠加到战略与执行类问题上。

### `mvp_delivery`
问题本质是做一个更小的可验证版本，并控制实现风险。
高频角色：`pm`、`engineer`、`designer`。

### `architecture_review`
问题本质是审查系统边界、耦合、复杂度、运维风险与回滚路径。
高频角色：`engineer`。

### `rollout`
问题本质是上线、推广、发布、扩量、回滚。
强调 execution gate。

### `research_validation`
问题本质是研究问题、方法设计、证据质量、外推边界。
高频角色：`researcher`、`analyzer`、`pm`。

### `mastery_repair`
问题本质是用户没真正掌握，需要诊断、纠偏、再练一轮。
高频角色：`teacher`、`analyzer`、`researcher`。

## 场景判定顺序

1. 先看用户是否显式要求场景词：如 `mvp`、`architecture`、`rollout`、`stage-gate`。
2. 再看角色与 mode 的组合：如 `ceo+investor+analyzer + decision` 强烈暗示 `strategic_bet`。
3. 再看 query 中的动作动词：如 “进入新市场”“要不要押注”“先做个最小版本”。
4. 都不明显时回退到 `general`。

## 阶段识别原则

- 战略类优先识别：`explore / validate / commit / scale / prune`
- 执行类优先识别：`discover / design / build / launch / stabilize / rollback`
- 教学类优先识别：`orient / explain / repair / rehearse / transfer`
- 若 query 未给出清晰阶段，则使用场景默认阶段。
