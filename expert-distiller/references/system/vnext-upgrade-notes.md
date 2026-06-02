# vnext upgrade notes

## 本轮重构主题

把最核心的瓶颈从“文档越来越多”转成“控制平面真的能编译这些文档”。

## 本轮新增

- 新增 `references/control-plane/*`
- 新增 `references/manifests/*`
- 新增 `scripts/compile_execution_plan.py`
- 新增 `scripts/assemble_prompt_context.py`

## 本轮重写

- `parse_slash_command.py` 改成从 manifest 解析角色与预设组合
- `resolve_role_combo.py` 改成从 combo manifest 解析仲裁协议
- `build_role_debate_prompt.py` 改成从 role manifest + combo manifest 构造骨架
- `plan_memory_retrieval.py` 改成从 mode manifest 读取允许类型与阈值，并支持 scenario / stage / owner_role / goal_function 偏置
- `build_memory_cards.py` 补齐 scenario / decision_stage / goal_function / owner_role / kill_criteria 等字段

## 这轮最重要的变化

1. query 不再直接跳到 prompt，而是先编译成 task object 与 execution plan。
2. scenario 与 stage 成为一等公民，不再只靠 role 名称推理。
3. role、combo、framework、output 的关系第一次被结构化。
4. memory 开始与 scenario / stage / role 绑定，而不是纯关键词召回。

## 下一轮最值得做的事

1. 把剩余角色都升级到统一的 kernel / capability / playbook schema。
2. 把 combo 再升级成更严格的 arbitration contract。
3. 让 memory merge 与 contradiction 逻辑也完全吃进新的 schema。
