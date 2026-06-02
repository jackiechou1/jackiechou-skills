# control plane overview

这套 skill 的核心是一层“控制平面”，不是散落 prompt 的集合。

control plane 的任务是把输入请求编译成稳定、可调试、可裁剪的执行系统，而不是把所有 references 全部塞进上下文。

## pipeline
1. parse request：规范化 slash、roles、显式场景线索。
2. compile task object：把 query 归一成 mode、style、scenario、stage、artifact type、risk。
3. compile execution plan：决定 entry route、workflow、role depth、frameworks、outputs、examples、memory。
4. assemble prompt pack：只加载 plan 指定资源，并按顺序组织。
5. produce response：先按 output contract 交付，再评估 memory writeback。

## control plane 要解决的五个问题

### 1. 这是什么任务
用 `task object` 把自由文本变成统一对象，避免每轮都从零猜测。

### 2. 这轮要不要升级为复杂执行
用 `entry_route` 区分 `lightweight` 和 `full_control_plane`。
典型升级信号：combo、panel、gate、memory、example、repair、复杂 scenario。

### 3. 这轮该读哪些层
不是所有角色都读完，也不是所有 framework 都上。加载顺序固定为：
- mode
- role depth
- combo / orchestration
- workflow
- frameworks
- outputs
- examples
- memory

### 4. 这轮怎么回答
output contract 决定必须出现的 section，workflow 决定 section 的顺序与推进节奏。

### 5. 这轮要不要沉淀到 memory
只有形成 durable insight，且字段足够完整，才进入写回评估。

## entry routes

### lightweight
适用于：单角色、低风险、无 gate、无复杂场景、无记忆需求。
目标：低开销但不失结构。

### full control plane
适用于：slash、combo、panel、memory、stage-gate、execution-gate、rollout、architecture、repair 等任务。
目标：优先稳定性与仲裁质量，而不是最少文件数。

## 关键产物
- task object：标准化问题对象
- execution plan：路由与装配决策
- prompt pack：本轮真正送入模型执行的上下文组合
- memory writeback candidate：需要沉淀时生成的卡草稿

## 最重要的设计原则
- 先编译，再回答
- 先定 scenario，再谈文风
- 先保留冲突，再做融合
- 先做 load budget，再决定是否多挂 example / memory
- 任何新增资源都应该能被 plan 消费，而不是只存在目录里
