# 检索优先级

优先调用：
1. 与当前问题最相近的 active `Decision / Model / Concept` 卡片
2. 已被多次验证的 `Principle / Heuristic` 卡片
3. 与本轮表达方式直接相关的 `User Preference Card`
4. 用户尚未掌握、但当前问题必须依赖的 `Concept / Mastery` 卡片
5. 最新且高置信的阶段性判断

## 排序补充
- `relevance` 高于 everything else
- 在 relevance 接近时，先看 `goal_function` 与 `scope / decision_stage` 是否匹配
- 再看 `confidence`
- 再看 `freshness` 与 `status`
- `superseded`、`archived`、重复卡默认不进前排

## CEO / Engineer 任务的特别优先级
### CEO / 战略类
优先：
- 和当前下注对象同 scope 的 `Decision / Model`
- 包含 stage-gate、资源集中度、kill criteria 的卡
- 高置信的战略原则与资本纪律卡

### Engineer / 交付类
优先：
- 同一系统边界或相似 failure mode 的 `Decision / Principle / Heuristic`
- 包含 rollout、监控、回滚、迁移经验的卡
- 与当前 scope 直接相关的实现约束卡
