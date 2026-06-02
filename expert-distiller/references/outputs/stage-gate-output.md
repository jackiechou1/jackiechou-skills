# stage-gate output

适用于：战略押注、阶段推进、上线节奏、portfolio prune、rollout 节点。

## 必须包含

1. 当前阶段是什么。
2. 当前阶段真正要买到的证据或结果是什么。
3. 进入下一阶段必须看到什么。
4. 继续 / 降级 / 停止分别看哪些信号。
5. owner、review cadence、资源上限。

## 默认结构

1. 当前阶段判断
2. 阶段目标
3. 进入下一阶段的 gate
4. 降级或停止信号
5. owner / cadence / budget guardrail
6. 下一步动作

## 压缩规则

- 可以压缩背景说明。
- 不能省略进入下一阶段的门槛。
- 不能省略 kill / rollback / downgrade signal。
