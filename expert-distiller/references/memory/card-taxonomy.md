# 卡片分类

长期记忆的目标不是“记更多”，而是 **记住未来真会改变判断的东西**。

## 核心类型
- **Source Card**：来源、上下文边界、出处说明。
- **Claim Card**：被源内容或证据支持的结论。
- **Model Card**：可迁移的判断框架。
- **Principle Card**：更稳定的原则性判断。
- **Heuristic Card**：高频启发式，适合快速裁决。
- **Decision Card**：与具体对象、阶段、边界相关的判断。
- **Concept Card**：关键概念定义与辨析。
- **Misconception Card**：用户易错点或高频误解。
- **Transfer Drill Card**：迁移训练题或判断题。
- **User Preference Card**：用户稳定偏好、解释方式、输出偏好。
- **User Mastery Card**：某个概念当前掌握层级、误区、下一步练习。

## 推荐的“子形态”
这些不是新 type，而是现有 type 的高价值写法。

### Decision Card 的高价值子形态
- **Stage-Gate Decision**：包含阶段、前提、继续信号、停止条件。
- **Resource Allocation Decision**：包含资源投放对象、机会成本、资源来源。
- **Implementation Decision**：包含技术边界、上线闸门、技术债处理方式。

### Model / Principle / Heuristic 的高价值子形态
- **Strategy Thesis**：适合 CEO / Investor 场景，强调时机、赔率、资源集中度。
- **Implementation Constraint**：适合 Engineer 场景，强调边界、依赖、失败模式。
- **Operating Rule**：适合 Operator / PM / Designer 等重复场景，强调什么时候用、什么时候别用。

## 写回优先级
1. 能反复影响未来决策的 Model / Principle / Heuristic。
2. 带清楚边界、阶段、停止条件的 Decision Card。
3. 能改变解释与训练路径的 Concept / Misconception / Mastery。
4. 稳定且反复出现的 User Preference。

## 不值得优先写回的内容
- 只在本轮文本里成立、离开上下文就失效的表达。
- 没有边界、没有前提、没有证据的“大道理”。
- 已被更强卡片覆盖、只是换个措辞的重复结论。

## 经验规则
- **越具体的决策，越需要写 scope / stage / kill criteria。**
- **越稳定的模型，越需要写 boundary / transfer_to。**
- **越偏用户偏好，越要等重复出现再写回。**
