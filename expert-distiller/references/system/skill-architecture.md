# skill architecture

这套 skill 的目标不是“会说很多角色话术”，而是把 query 编译成一个稳定的多角色执行系统。

## architecture layers

### 1. control plane
- `SKILL.md`
- `references/control-plane/*`
- `references/manifests/*`
- `scripts/compile_execution_plan.py`
- `scripts/assemble_prompt_context.py`

这一层负责：任务归一、入口升级、workflow 选择、预算控制、资源装配。

### 2. mode layer
- `references/modes/*`
- `references/manifests/mode-manifest.json`

这一层回答当前是在 distill / analyze / teach / drill / decision / synthesize / learn 的哪一种工作方式。

### 3. role layer
- `references/roles/*.md`
- `references/roles/<role>/*`
- `references/manifests/role-manifest.json`

这一层回答谁在看问题、各自的 goal function、veto boundary、深度链路是什么。

### 4. combo / orchestration layer
- `references/role-combos/*`
- `references/orchestration/*`
- `references/manifests/combo-manifest.json`
- `references/manifests/workflow-manifest.json`

这一层回答多角色如何分歧、裁决、融合，以及 workflow 怎样改变回答顺序。

### 5. framework layer
- `references/frameworks/*`
- `references/manifests/framework-manifest.json`

这一层回答当前应该用什么思维框架来约束判断。

### 6. output layer
- `references/outputs/*`
- `references/manifests/output-manifest.json`

这一层回答最终结果应该长什么样，哪些 section 不能省。

### 7. example layer
- `references/examples/*`
- `references/examples/example-manifest.json`
- `scripts/select_example_context.py`

这一层只负责定形，不定义主能力。

### 8. memory layer
- `references/memory/*`
- `scripts/build_memory_cards.py`
- `scripts/merge_memory_cards.py`
- `scripts/plan_memory_retrieval.py`

这一层回答什么值得沉淀、怎样避免重复、怎样只注入真正改变本轮判断的卡。

### 9. verification layer
- `tests/*`
- `scripts/run_regression_suite.py`

这一层回答核心编译脚本和高频路径有没有被改坏。

## lifecycle
1. parse slash
2. compile task object
3. compile execution plan
4. assemble prompt pack
5. produce response
6. evaluate memory writeback

## key design rules
- manifests 是控制关系的唯一真源，脚本应少硬编码。
- workflow 要能进入 prompt 装配，而不是停留在 plan 名称上。
- examples 与 memory 都是增强层，不是主事实层。
- 加资源之前先算预算。
