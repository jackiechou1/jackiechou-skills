# plan compiler rules

`compile_execution_plan.py` 是 control plane 的第一入口。它的任务不是“猜一个 prompt”，而是产生可调试的执行计划。

## 编译顺序
1. 解析 slash，得到 style、roles、seat order。
2. 推断 mode。
3. 推断 scenario 与 stage。
4. 判断 stage-gate、execution-gate、memory、example、repair、panel 信号。
5. 选择 role depth。
6. 选择 combo / panel contract。
7. 选择 workflow。
8. 选择 frameworks。
9. 选择 output contracts。
10. 生成 memory policy 与 example policy。
11. 决定 entry route 与 context budget。
12. 产出 context files。

## compiler 必须做出的显式决策
- 这轮是 `lightweight` 还是 `full_control_plane`
- 为什么升级
- 哪些文件是强制加载，哪些只是可选增强
- workflow 是否需要比默认 mode workflow 更强的场景 override
- 是否需要第二个 example 或第二张以上 memory 卡

## 编译约束
- 角色不能越权；深度加载必须服从 role manifest。
- combo 不能退化成简单拼接；必须读取 arbitration variables。
- scenario 优先于“凭感觉挑 framework”。
- output contract 必须和角色数量、workflow、gate 信号匹配。
- `needs_example=false` 时，不要把 examples 当装饰自动塞入。
- `needs_memory=true` 也不代表一定注入；还要经过 retrieval gating。

## 什么时候优先复杂 plan
满足以下任意两项时，优先复杂 plan：
- 组合角色
- 明确 stage / gate
- 显式要策略 / 架构 / rollout
- 明显需要 long-term memory
- 明显需要 few-shot 稳结构
- 要求 repair 或 panel 裁决

## 好的 plan 应该具备
- 可解释：为什么选这些角色层与 frameworks
- 可裁剪：预算紧时知道先删什么
- 可组合：workflow、output、example、memory 能相互兼容
- 可验证：相同 query 可以重复得到稳定路由
