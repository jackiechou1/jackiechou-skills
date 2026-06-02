# 卡片合并策略 v2

## 目标
避免长期记忆越写越碎，形成一堆近似重复卡，同时又不把阶段差异、目标函数差异与边界差异粗暴抹平。

## 先判四件事
1. **是不是同类型、同主题的近似卡**
2. **scope 是同一层，还是阶段变化 / 场景变化**
3. **goal function 是否相同**
4. **差异是 refinement，还是同 scope 下的真实冲突**

## 匹配强度
### 高匹配
- `canonical_key` 相同
- 同 type、title/alias 明显重合
- 同 type、scope 相同，且 summary 指向同一核心结论

### 中匹配
- 同 type、title 不完全一样，但 aliases、scope、summary 有明显语义重叠
- 典型场景：同一偏好被换一种更精确说法表达出来
- 或同一决策对象进入相邻 stage，但主命题仍然一致

### 低匹配
- 只是大主题相近，但 scope 不同、层级不同，或语义重叠过弱
- 或同一对象但 goal function 完全不同

## refinement 与 conflict 的区分
### 视为 refinement
- 新卡是在把旧卡说得更清楚、更具体
- 新卡主要补充：边界、前提、failure mode、kill criteria、review cadence
- 常见信号：
  - “不是……而是……”
  - “更准确地说……”
  - “更具体地说……”
- 这类通常走 `merge`

### 视为 same-scope conflict
- 同一 scope + 同一 stage + 同一 goal function 下，新旧结论方向相反或边界明显冲突
- 这类通常走 `supersede`

### 视为 scope / stage shift
- 看起来像冲突，但其实是阶段不同、上下文不同、资源约束不同、目标函数不同
- 这类通常走 `parallel`

## 处理规则
- **高匹配 + 不冲突**：`merge`
- **中匹配 + refinement**：`merge`
- **冲突 + scope / stage / goal function 不同**：`parallel`
- **冲突 + same scope**：`supersede`
- **低匹配**：`keep-separate`

## 合并时保留什么
1. 更准确或更高置信的 title 作为主 title
2. 被合并掉的旧 title 放入 aliases
3. retrieval triggers 合并去重
4. evidence、boundary、transfer_to 尽量保留互补信息
5. 若 scope 一宽一窄，优先保留更贴近当前主卡的 scope，不把广域表述硬覆盖窄域判断
6. 对 decision 卡，优先保留 `decision_stage`、`goal_function`、`kill_criteria`、`review_cadence`

## 类型级别的松紧
### 更适合宽松 merge 的类型
- `preference`
- `mastery`
- `misconception`
- `concept`
- `principle`

### 更适合保守 merge 的类型
- `decision`
- `claim`
- `source`

原因：后者更容易因阶段、证据、口径变化而误合并。

## 合并后的目标
- 减少重复
- 提高 precision
- 不丢边界
- 不抹平阶段差异
- 让 retrieval 时更容易取到“当前最应该生效”的那张卡
