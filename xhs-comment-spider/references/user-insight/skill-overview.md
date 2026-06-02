---
name: user-insight
version: "1.0.0"
description: "用户洞察与人群拆解专家。当用户要做用户研究、人群细分、画像拆解、评论洞察、需求/痛点挖掘、产品立项调研、竞品调研、用户流失分析时使用。能把模糊的人群标签拆成活生生的具体人（千机塔 8 层），也能把原始评论/访谈数据转化为九要素结构化洞察报告（用户洞察画布）。适用输入：小红书评论、用户访谈、问卷数据、社媒舆情、一段业务问题描述。"
argument-hint: "调研主题 or 人群描述 or 数据文件路径"
allowed-tools: Read, Write, Bash, AskUserQuestion
author: user-insight-skill
license: MIT
user-invocable: true
---

# user-insight · 用户洞察与人群拆解 Skill

> **一句话**：把"模糊标签"拆成"活生生的人"，把"原始评论"炼成"可决策报告"。

## 能力边界

| 能做 | 不能做 |
|------|--------|
| 人群拆解（千机塔 8 层） | 爬取数据（需配合 MediaCrawler / xhs-research） |
| 评论/访谈定性分析 | 大规模定量建模 |
| 九要素洞察报告 | 最终业务决策 |
| 真伪需求判别 | 心理咨询 / 医疗诊断 |

---

## Step 0：判断模式（关键！先读后做）

收到任务后，**先读本节**判断用户意图属于哪种模式，再进入对应 workflow。

| 模式 | 触发关键词 | 执行文件 |
|------|------------|----------|
| **Mode A 人群拆解** | "拆人群"、"用户分类"、"人群画像"、"看清楚这群人是谁"、"我只有一个人群标签" | `workflows/persona-qianjita.md` |
| **Mode B 洞察分析** | "分析评论"、"调研报告"、"痛点挖掘"、"需求挖掘"、"洞察"、"我有一堆数据" | `workflows/canvas-insight.md` |
| **Mode C 端到端** | "从头到尾"、"完整调研"、"先拆人再分析"、"立项调研" | `workflows/full-pipeline.md` |

**判断优先级**：
1. 用户明确指定模式（"用千机塔"、"用画布"）→ 直接按指定执行
2. 输入是**一段人群描述/标签**（少量文字，没有数据）→ Mode A
3. 输入是**原始数据**（评论列表、访谈记录、问卷）→ Mode B
4. 输入是**业务问题 + 数据**且要求完整报告 → Mode C
5. 无法判断 → 用 AskUserQuestion 工具让用户选择

---

## Step 1：Read 对应 workflow 文件

```
Read workflows/{mode}.md
```

每个 workflow 文件内含完整的 System Prompt、工作步骤、输出格式、硬性纪律。**严格遵守该文件**。

---

## Step 2：按需读取知识库（渐进披露）

workflow 会在适当步骤指示你读取以下知识文件。**不要一次性全读**，按需读：

| 知识文件 | 何时读 |
|----------|--------|
| `knowledge/qianjita-8-layers.md` | Mode A 或 C 第二步：爬塔时 |
| `knowledge/canvas-9-elements.md` | Mode B 或 C 做画布分析时 |
| `knowledge/demand-scoring.md` | 遇到"求 XX"、"想要 YY"类需求要判真伪时 |

---

## Step 3：按需读取输出模板

| 模板 | 何时读 |
|------|--------|
| `templates/persona-report.md` | Mode A/C 输出人群画像 |
| `templates/insight-canvas.md` | Mode B/C 输出九要素报告 |
| `templates/handoff-checklist.md` | Mode A 或 C 的最后一步做交接清单 |

---

## Step 4：写报告前的必做确认

**若用户输入不完整**（没说业务目标 / 没说数据源 / 没说交付对象），先用 AskUserQuestion 补齐以下 4 项：

1. 数据源有哪些？（贴给你 / 指定抓取范围 / 文件路径）
2. 业务目标是？（拉新 / 留存 / 复购 / 新品立项 / 竞品调研）
3. 输出深度？（quick 快速诊断 / deep 完整报告）
4. 交付对象？（高管汇报 / 产品立项 / 运营执行）

**已有完整输入** → 跳过，直接进入 workflow。

---

## Step 5：输出报告 + 落地动作

**硬性纪律（全模式共用）**：

1. **数据驱动**：每个结论必配引用（用户原话 + 来源 URL / 频次）
2. **防幻觉**：不确定就写"【数据不足】样本量 N，建议补充 XX"
3. **真伪需求判别**：对"求/想要/希望"类发言用五维评分（见 `knowledge/demand-scoring.md`）
4. **正反并陈**：矛盾观点两边都呈现
5. **本周可执行 3 个动作**：每份报告结尾必须有（防洞察停留在纸面）

**保存路径**（Write 时）：`{工作目录}/user-insight-reports/{主题}-{YYYYMMDD}.md`

---

## 与其他工具的串联

```
数据采集                评论过滤             本 Skill              业务决策
MediaCrawler/xhs  →  信号挖掘管道      →  user-insight      →  产品/运营执行
(detail 模式)        (需求/痛点/吐槽)      (Mode B or C)
```

也可独立运行：用户直接贴一段评论 / 一段人群描述即可。

---

## 文件清单

```
user-insight-skill/
├── SKILL.md                              # 你正在读的
├── README.md                             # 人类使用手册
├── ARCHITECTURE.md                       # 架构设计说明
│
├── workflows/
│   ├── persona-qianjita.md              # Mode A 千机塔人群拆解
│   ├── canvas-insight.md                # Mode B 画布九要素洞察
│   └── full-pipeline.md                 # Mode C 端到端
│
├── knowledge/
│   ├── qianjita-8-layers.md             # 千机塔方法论
│   ├── canvas-9-elements.md             # 用户洞察画布方法论
│   └── demand-scoring.md                # 真伪需求五维评分
│
└── templates/
    ├── persona-report.md                # 人群画像输出模板
    ├── insight-canvas.md                # 九要素报告模板
    └── handoff-checklist.md             # 交接清单模板
```
