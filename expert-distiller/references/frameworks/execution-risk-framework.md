# execution-risk framework

执行风险不要只写成“有风险”，而要拆成不同来源的失败模式。

## 四类风险

1. **build risk**
   - 需求理解错、范围切分错、技术路径错。

2. **launch risk**
   - 上线依赖未满足、回滚不清楚、观测不足、owner 缺失。

3. **operational risk**
   - 运行成本、告警负担、人工介入、跨团队 handoff 出错。

4. **recovery risk**
   - 出问题后能不能快速发现、定位、止损、恢复。

## 评估问题

- 最可能先坏的是哪一层？
- 哪些风险能在上线前消掉，哪些只能通过 guardrail 降低？
- 监控、回滚、owner、review cadence 是否清楚？
- 是否存在单点失败或高耦合改动？

## 输出要求

至少明确：
- 最小可行实现
- 上线前 gate
- 观测指标
- 回滚条件
- owner 与响应节奏
