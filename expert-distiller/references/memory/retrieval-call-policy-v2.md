# retrieval call policy v2

只有当长期记忆能真实改变本轮回答时，才做 retrieval。

## 触发条件

- 用户显式要求结合历史偏好、之前结论、之前的学习状态
- 当前问题是策略、阶段闸门、架构、rollout、mastery repair 这类历史很可能改变判断的任务
- execution plan 把 `needs_memory` 置为 true

## 三层 gating

1. **mode gating**
   只允许当前 mode 白名单中的 type 进入候选集。

2. **scenario + stage gating**
   优先注入同场景、同阶段或近邻阶段的卡。

3. **owner_role + goal_function gating**
   角色化回答时，优先注入与当前主角色目标函数兼容的卡。

## 不要 retrieval 的情况

- 纯闲聊
- 当前问题完全不依赖历史偏好或历史判断
- 候选卡分数太低、错场景、错阶段、或与第一名差距过大
