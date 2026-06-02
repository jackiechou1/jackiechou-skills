# framework routing

framework 不是装饰性知识点，而是编译器选中的约束工具。

## 选择顺序

1. 先取 mode 默认 framework。
2. 再叠加 scenario 默认 framework。
3. 再叠加 combo contract 要求的 framework。
4. 最后按优先级去重排序。

## 典型路由

### 单角色 distill
- `distillation-framework`
- `confidence-boundary-framework`

### strategic bet
- `decision-framework`
- `stage-gate-framework`
- `evidence-ladder-framework`
- 必要时再加 `fusion-framework`

### mvp / rollout / architecture
- `execution-risk-framework`
- `systems-tradeoff-framework`
- `decision-framework`

### teaching / repair
- `concept-explainer-framework`
- `mastery-framework`
- `confidence-boundary-framework`
- 需要深挖时再加 `socratic-depth-framework`

## 路由禁忌

- 不要因为 framework 多就全部加载。
- 不要把 framework 当输出模板；framework 是判断过程，不是展示层。
- 不要让同一类 framework 重复表达同一种要求。
