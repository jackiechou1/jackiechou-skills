# memory injection policy

记忆层必须服从控制平面，不允许“只要查到就注入”。

## 三层 gating

1. **mode gating**
   只允许当前 mode 白名单中的 card type 进入候选集。

2. **scenario + stage gating**
   决策与执行类任务优先匹配同场景、同阶段或近邻阶段的 card。

3. **goal_function + owner_role gating**
   角色化输出时，优先给与当前主角色目标函数兼容的卡。

## 注入规则

- 默认只注入 1 到 3 张真正改变回答的卡。
- 第一名卡与后续卡差距太大时，直接只注入第一张。
- `preference` 类卡不要压过 `decision / model / principle`。
- `superseded`、`archived` 默认不注入。
- 有 stage 但 stage 明显错位的卡，只能作为低权重参考。

## 写回规则

- 当前回答形成 durable insight 时才考虑写回。
- 写回时尽量补齐：`scenario`、`decision_stage`、`goal_function`、`owner_role`、`kill_criteria`。
- 近似卡优先 merge；真冲突再 supersede；阶段不同优先 parallel。
