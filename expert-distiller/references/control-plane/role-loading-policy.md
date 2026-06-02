# role loading policy

控制平面不要一次性把所有角色文件读完，而要按 `controller -> kernel -> capability -> playbook` 的顺序按需加载。

## controller

始终先读 controller。它定义：
- 这个角色优化什么
- 不优化什么
- 何时该调用
- 何时不该调用

## kernel

只有当角色被选中为本轮主角，或该角色拥有深层结构时再读 kernel。
目前深层试点角色：
- `ceo`
- `engineer`

## capability

按 mode 只读当前能力层：
- `analyze` / `synthesize` → analyze capability
- `decision` → decision capability
- 用户显式要“怎么推进 / 怎么设计路径 / 怎么分阶段做” → design capability

## playbook

只在场景命中时读取 playbook，不要把 playbook 当常驻背景。
典型命中：
- `ceo` + `strategic_bet`
- `ceo` + `market_entry`
- `engineer` + `mvp_delivery`
- `engineer` + `architecture_review`
- `engineer` + `rollout`

## 角色深度降级策略

如果某角色暂时只有 controller：
1. 仍然允许进入 plan。
2. 但 assembly 时只读 controller。
3. 组合角色需要从 combo contract 和 framework 补足结构化约束。

## 角色装配禁忌

- 不要把 `ceo`、`investor`、`analyzer` 写成同一种顾问腔。
- 不要让 `engineer` 只说“能做 / 不能做”，而不说边界、观测、回滚。
- 不要让 `teacher` 只会重述，不会诊断理解断层。
