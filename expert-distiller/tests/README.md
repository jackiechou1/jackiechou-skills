# Regression Tests

这个目录用于给 skill 的脚本层做轻量回归验证，避免继续迭代把关键控制平面改坏。

## 覆盖范围
- slash 解析
- role debate prompt 骨架
- few-shot 选例
- memory merge
- memory retrieval gating
- compile execution plan
- prompt assembly

## 运行方式
在 skill 根目录执行：

```bash
python3 scripts/run_regression_suite.py
```

## 设计原则
- fixtures 放输入
- golden 放期望结果
- 回归检查优先验证关键行为，不追求对整段自然语言做脆弱的全文精确比对
- 新增控制平面字段时，优先给 compile / assembly 增加覆盖
