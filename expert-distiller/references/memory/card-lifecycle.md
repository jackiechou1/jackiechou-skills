# 记忆卡生命周期

## 状态流转
1. `candidate`：本轮刚识别出可能值得沉淀
2. `active`：已通过闸门，适合未来召回
3. `merged`：内容已被并入更强卡片
4. `superseded`：同一 scope 下被更强证据替代
5. `parallel`：与别的卡片并行存在，等待后续裁决
6. `archived`：长期不再召回，仅保留历史

## 生命周期规则
- 新卡默认从 `candidate` 开始，不直接假设自己就是 active。
- merge 后，弱卡应变为 `merged`，并指向新的 active 卡片。
- supersede 只在同一 scope 下成立。
- parallel 状态通常是阶段变化、边界差异或证据未决的结果。
- archived 不等于删除；它只是退出常规召回。
