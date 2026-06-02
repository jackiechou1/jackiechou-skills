# slash 规范

## 基本语法
- `/slash expert`
- `/slash teacher`
- `/slash pm+engineer`
- `/slash ceo + investor`
- `/slash pm+engineer+designer`
- `/slash pm, engineer, designer`

## 解析规则
1. 只解析 `/slash` 后的英文风格 token。
2. 允许 `+` 或 `,` 作为角色分隔符。
3. 允许分隔符两侧有空格。
4. 支持单角色、双角色和三角色 panel；超过三个角色时回退到 `expert`。
5. 识别同义词后统一映射到规范角色名。
6. 组合角色识别时顺序无关；若命中预设组合，输出顺序使用预设 order。
7. 角色去重；重复写同一角色只保留一次。
8. 无法识别时回退到 `expert`。
