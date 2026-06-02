# output routing

output contract 是执行约束，不只是 md 说明文档。

## 选择规则

1. 单角色默认用 mode 对应 output。
2. 双角色先用 `role-debate-output`，再接 `fusion-output`。
3. 三角色先用 `panel-debate-output`，再接 `fusion-output`。
4. 一旦 `needs_stage_gate=true`，追加 `stage-gate-output`。
5. 一旦 `needs_execution_gate=true`，必须在主输出中包含 execution gate section。

## contract 要求

每个 output contract 至少要提供：
- 必须出现的 section
- 适用的 role count
- 是否适合作为首层输出，还是附加输出
- 哪些 section 可以压缩，哪些绝不能省略

## 输出裁剪规则

- panel 输出时，每个角色只留最高价值判断。
- 双角色输出时，先保留分歧，再谈融合。
- teaching 与 drill 输出必须让用户参与，而不是单向讲完。
