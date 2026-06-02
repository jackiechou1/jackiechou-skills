# example schema

每个 example pack 都是一个“可迁移的执行形状”，不是完整答案模板。

## required sections
1. `why load this example`: 说明这个示例解决什么稳定性问题。
2. `task signature`: 写清适用的 mode / style / scenario / stage / outputs / memory events。
3. `representative user request`: 给出代表性请求。
4. `compiled plan hints`: 写出编译后 plan 的关键决策信号。
5. `response blueprint`: 明确回答顺序、席位顺序、裁决顺序。
6. `voice excerpt`: 给一小段语气示例。
7. `anti-patterns`: 说明不要复制的坏习惯。
8. `transfer rule`: 强制把示例当结构迁移，而不是文案复用。

## strongly recommended sections
- `gate criteria`: 适用于 stage-gate / execution-gate
- `memory behavior`: 适用于 recall / writeback / conflict
- `multi-turn note`: 适用于 panel、repair、教学循环
- `failure mode`: 说明示例最容易被错误使用的方式

## design rules
- example 必须对齐 control plane：mode、scenario、stage、output contract、workflow 都应可读。
- 多角色 example 必须写明共同目标函数、冲突点、仲裁变量。
- 涉及 memory 的 example 必须说明记忆以何种 section 进入回答，而不是随意插话。
- 单个 example 应该能在截断后仍保留骨架，所以最重要的信息放前面。
