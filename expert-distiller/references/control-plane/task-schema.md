# task schema

控制平面不会直接把用户请求当 prompt 文本，而是先转换成统一任务对象。

## task object 字段
- `query`: 用户原始请求。
- `mode`: `distill / analyze / teach / drill / decision / synthesize / learn`。
- `style`: 规范化后的风格，如 `expert`、`pm+engineer`、`ceo+investor+analyzer`。
- `roles`: 按 seat order 排好的角色列表。
- `scenario`: 任务地形，如 `strategic_bet`、`mvp_delivery`、`architecture_review`。
- `stage`: 当前阶段，如 `explore / validate / commit / launch / stabilize / repair`。
- `artifact_type`: 输入材料类型，归一到 `article / memo / report / transcript / code / generic`。
- `risk_level`: `low / medium / high`。
- `needs_memory`: 是否值得做长期记忆召回与写回评估。
- `needs_example`: 是否需要 few-shot 稳结构。
- `needs_stage_gate`: 是否必须显式输出阶段闸门。
- `needs_execution_gate`: 是否必须显式输出执行闸门。
- `primary_output`: 主输出契约，如 `decision-output` 或 `panel-debate-output + fusion-output`。
- `user_intent`: 用户真正想推进的动作，如 `should_invest_now`、`plan_mvp`、`repair_understanding`。

## execution plan 补充字段
task object 之外，plan 至少还应包含：
- `entry_route`: `lightweight` 或 `full_control_plane`
- `escalation_reasons`: 为什么升级到完整控制平面
- `workflow`: 本轮推进链路
- `workflow_file`: 对应 workflow 文档
- `role_depth`: 每个角色真正加载的层
- `frameworks`: 本轮判断约束
- `output_contracts`: 本轮交付契约
- `memory_policy`: 记忆检索与注入规则
- `example_policy`: few-shot 选择与补例规则
- `context_budget`: 本轮预算上限
- `context_files`: 本轮应该被装配的资源清单

## 设计原则
1. 先归一任务对象，再选角色与 framework。
2. `mode` 决定主工作方式，`scenario` 决定任务地形，`style` 决定席位与仲裁。
3. `stage` 不确定时用场景默认值，不要空着不管。
4. `needs_memory` 与 `needs_example` 是 plan 决策，不是永远开启。
5. task object 与 plan 必须可调试、可落盘、可复现。
