# example selection policy

few-shot 的任务是稳定执行形状，而不是扩充事实知识。

## route examples through the plan
先看 plan，再选例：
1. mode
2. exact style 或 role family
3. scenario
4. stage
5. output contract
6. framework
7. memory event / stage-gate / execution-gate / repair / panel

## primary selection rules
- style 精确命中优先于文风相似。
- scenario 与 stage 命中优先于泛化通用示例。
- output contract 命中优先于只是同 role 的示例。
- 需要 memory 时，优先含 `recall` / `writeback` / `conflict` 的示例。
- 需要 execution gate 时，优先含 `execution-gate` / `rollout` / `rollback` 的示例。
- 需要 panel 时，优先含 `panel` 与 `multi-turn` 的示例。

## secondary example rules
只在以下情况加第二个示例：
- 主示例没有覆盖 memory 事件，但任务需要 recall / writeback / conflict
- 主示例覆盖了 role combo，但没有覆盖当前 stage-gate / execution-gate
- 主示例覆盖单轮形状，第二个示例用于补 multi-turn / panel follow-up
- 第二个示例能补主示例缺失的关键 output 或 stage

## transfer rules
- 迁移的是顺序、角色压缩方式、gate 结构、section 组织。
- 不迁移事实、数据、结论。
- 语气只取 1 小段，不要复用整段措辞。

## do not
- 不要把 examples 当完整答案拼接进去。
- 不要一次性加载整个 examples 目录。
- 不要因为 style 相似就忽略 scenario 不匹配。
- 不要让第二个示例重复第一个示例已经提供的核心结构。
