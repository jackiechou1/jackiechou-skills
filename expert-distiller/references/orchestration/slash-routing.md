# slash routing

slash 是显式控制信号，不只是风格提示。

## precedence
1. 用户显式 `/slash`
2. 识别 preset combo / panel
3. 单角色协议
4. 默认 `expert`

## normalize rules
- `/slash teacher` 偏教学、脚手架、迁移练习
- `/slash expert` 偏高阶拆解、结构化判断、教练式推进
- `/slash a+b` 视为双角色组合；输出顺序以 combo manifest 为准
- `/slash a+b+c` 或 `/slash a, b, c` 视为 panel；先给短席位判断，再给冲突矩阵与裁决
- 不合法或未知 style 回退到 `expert`

## slash does not decide everything
slash 决定的是显式席位与偏好，不会跳过以下步骤：
- mode 推断
- scenario / stage 推断
- workflow 选择
- output contract 选择
- memory 与 example gating

## slash anti-patterns
- 不要因为用户写了 `/slash ceo` 就跳过场景判断。
- 不要因为 slash 明确，就无视默认 workflow。
- 不要把 `/slash teacher+analyzer` 平均成普通解释文。
