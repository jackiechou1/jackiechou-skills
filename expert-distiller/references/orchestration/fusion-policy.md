# fusion policy

融合不是平均主义，而是把冲突变成阶段性裁决。

## fusion order
1. 抽取共同认可的事实、约束、判断。
2. 明确仍存在的分歧。
3. 说明本轮主导目标函数。
4. 给出综合结论。
5. 写出成立前提、边界、下一步动作。

## good fusion must answer
- 为什么这次不是另一个角色的默认最优解？
- 当前结论在哪些前提下会反转？
- 当前判断更像 explore / validate / commit / rollout 的哪一阶段？
- 如果只能执行一个下一步，是什么？

## fusion outputs should separate
- reversible recommendation：可试错、可快速回收的动作
- irreversible recommendation：需要 gate、owner、观察指标的动作
- deferred questions：本轮不该假装已经解决的问题

## anti-patterns
- 不要把所有 tension 写成“平衡一下”。
- 不要忽略 veto role 的硬边界。
- 不要省略成立条件与 kill criteria。
