# routing rules

现在的路由不是“看起来像什么就读什么”，而是先走控制平面，再决定最小必要加载。

## 六步路由
1. parse slash：识别显式 style、combo、panel。
2. infer mode：判断主工作方式。
3. infer scenario and stage：识别任务地形与当前阶段。
4. compile execution plan：决定 role depth、workflow、framework、output、example、memory。
5. assemble prompt pack：按预算与顺序加载资源。
6. render response：先按 contract 交付，再判断是否写回 memory。

## route precedence
- 用户显式 `/slash` 优先于隐式推断
- scenario override 优先于 mode 默认 workflow
- combo / panel contract 优先于单角色直答
- stage-gate / execution-gate 优先于普通建议结构
- retrieval gating 优先于“我记得你之前说过”式随意召回

## escalation triggers
遇到以下任一情况，应从 lightweight 升级为 full control plane：
- slash
- combo 或 panel
- stage-gate / execution-gate
- memory recall / writeback / conflict
- repair loop
- architecture review / strategic bet / rollout

## downgrade rules
- 三席目标函数高度重复时，可降为双席，但要保留关键 tension。
- scenario 其实是 general，且没有 gate / memory / example 需求时，可退回 lightweight。
- workflow 已经足够描述推进顺序时，不必额外加载冗余 example。

## routing anti-patterns
- 不要先读角色文案，再倒推 scenario。
- 不要用更多 framework 替代更准的 scenario。
- 不要把 combo 当风格标签处理。
- 不要跳过 workflow，直接让 output contract 接管一切。
