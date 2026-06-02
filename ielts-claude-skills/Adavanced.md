我看完 v3.1 的实现后，结论是：

**v3.1 已经完成了“最小学习闭环”，但还没有到“雅思备考系统”的层级。**
它现在像一个能记录、能复盘、能生成今日任务的 AI 教练雏形；v4.0 应该把它升级成：**有学生画像、有分数目标、有题型维度、有模块化教学内容、有更强诊断能力的 IELTS Coach System。**

---

# 一、v3.1 总体实现效果分析

## 1. v3.1 做得好的地方

### 第一，核心闭环已经跑通

v3.1 的主链路是成立的：

```text
用户练习 / 批改
→ 输出 IELTS_EVENT
→ Claude 本地保存到 ~/.ielts/events.jsonl
→ summarize_events.py 统计
→ generate_plan.py 生成今日任务
```

我实际检查了 v3.1 包，Claude 版包含：

```text
ielts
ielts-diagnosis
ielts-writing
ielts-reading
ielts-listening
ielts-speaking
ielts-vocab
shared/scripts
shared/references
```

这说明 v3.1 已经不是单纯 prompt，而是有了轻量数据层和脚本层。

---

### 第二，`IELTS_EVENT` 是正确的架构选择

v3.1 最大价值不是某一个 Skill，而是统一了记录格式。

它让 Claude 和 ChatGPT 可以共用同一个事件结构：

```json
{
  "event_type": "writing_review",
  "module": "writing",
  "score": {
    "range": [6.0, 6.5],
    "confidence": "medium"
  },
  "error_tags": ["TR-UNDERDEVELOPED"],
  "next_actions": ["Rewrite one body paragraph."]
}
```

这很好，因为后续所有功能都可以围绕事件数据生长：

* 批改历史
* 错题本
* 高频错误
* 今日任务
* 周报
* Dashboard
* 备考计划

**所以 v4.0 不应该推翻这个设计，而是继续强化它。**

---

### 第三，写作模块已经明显领先其他模块

`ielts-writing` 现在有三阶段闭环：

```text
Diagnose → Repair → Reattempt
```

这是专业教学里非常重要的结构。它避免了 AI 一次性给学生十几个建议，最后学生不知道怎么改。

写作模块现在已经能做到：

* 给 band range
* 给 confidence
* 给四项评分
* 给证据
* 给 top error tags
* 给重写任务
* 输出 IELTS_EVENT

这是 v3.1 里完成度最高的部分。

---

### 第四，错误标签体系开始有教学价值

`error-tags.md` 不只是标签列表，还加入了：

* Meaning
* Detect when
* Training action
* Review trigger

这一步很关键。因为雅思教学不只是告诉学生“你错了”，而是要告诉他：

> 为什么错？
> 怎么练？
> 下次如何判断是否改善？

这让系统开始有“老师感”。

---

## 2. v3.1 的主要不足

## 不足 1：没有学生画像，计划还不够个性化

现在 `generate_plan.py` 主要根据事件里的错误标签生成任务，但它不知道：

* 学生目标分是多少
* 当前分是多少
* 考试日期是什么时候
* 是 Academic 还是 General Training
* 每天能学多久
* 是否有小分要求
* 哪一科最影响总分

所以 v3.1 的计划逻辑是：

```text
你最近错什么 → 今天练什么
```

但 v4.0 应该升级成：

```text
你目标是什么
+ 你现在在哪
+ 你最近错什么
+ 离考试还有多久
→ 今天最值得练什么
```

这是 v4.0 最重要的升级点。

---

## 不足 2：事件数据还偏“结果记录”，不是“学习证据库”

v3.1 的 IELTS_EVENT 已经能记录分数、标签和行动，但还不够细。

比如阅读和听力事件最好记录：

```json
{
  "question_type": "T/F/NG",
  "user_answer": "FALSE",
  "correct_answer": "NOT GIVEN",
  "mistake_reason": "missing information treated as contradiction",
  "evidence_location": "paragraph C"
}
```

写作事件最好记录：

```json
{
  "word_count": 278,
  "task_type": "task2_opinion",
  "prompt_topic": "education",
  "score_blockers": ["TR", "LR"]
}
```

否则未来 Dashboard 或周报只能说：

> 你 TR-UNDERDEVELOPED 很多。

但不能说：

> 你在 opinion essay 的主体段解释链连续 4 次不足，尤其缺 consequence sentence。

v4.0 要把事件从“日志”升级成“可分析学习证据”。

---

## 不足 3：阅读、听力、口语、词汇模块仍然偏薄

v3.1 的非写作模块已经有基本工作流，但深度还不够。

例如阅读现在有：

```text
识别题型 → 定位证据 → 解释正误 → 打标签
```

但缺少更完整的题型流程库：

* T/F/NG
* Matching Headings
* Multiple Choice
* Summary Completion
* Matching Information
* Matching Features
* Sentence Completion

听力也类似，需要更细：

* Section 1 信息填空
* Section 2 地图题
* Section 3 多选 / matching / opinion shift
* Section 4 学术独白填空
* distractor 信号库
* spelling / number / date 错误分类

口语需要更细：

* Part 1 扩展规则
* Part 2 素材复用但不背诵
* Part 3 抽象化推理
* pronunciation chunking
* fluency repair

词汇需要从“词汇建议”升级成：

* task-based phrase bank
* safe / unsafe synonym
* collocation bank
* paraphrase recognition
* review card

---

## 不足 4：计划引擎有价值，但规则还是硬编码

`generate_plan.py` 目前内置了一批 `TAG_ACTIONS`。这能跑，但扩展性一般。

问题是：

* 新增标签时要改脚本
* 标签解释和训练动作同时存在于 `error-tags.md` 和脚本里，容易重复维护
* 计划没有读取学生目标和考试日期
* 没有区分“考前冲刺”和“长期备考”
* 没有周计划，只是今日计划

v4.0 应该把计划规则拆出来，让脚本读取配置，而不是把教学逻辑硬写在 Python 里。

---

## 不足 5：Claude 版和 ChatGPT 版还只是“兼容”，不是“产品化适配”

v3.1 的 ChatGPT 版能输出 `IELTS_EVENT`，这是正确方向。

但 ChatGPT 版还可以继续优化：

* 每次反馈后输出「可复制学习记录」
* 支持用户粘贴多条 IELTS_EVENT 后生成周报
* 支持手动维护 learning log
* 支持把事件导出为 Markdown / JSONL
* 不依赖本地脚本，也能完成轻量复盘

Claude 版则应该强化：

* 自动保存
* 自动读取 profile
* 自动生成计划
* 本地 backup/export
* 可选 Dashboard

---

# 二、v4.0 的核心定位

我建议 v4.0 的定位是：

> **IELTS Coach System v4.0：从“事件记录闭环”升级为“目标驱动的个性化备考系统”。**

v3.1 解决的是：

```text
我练了什么 → 我错了什么 → 今天练什么
```

v4.0 要解决的是：

```text
我的目标是什么
→ 当前差距在哪里
→ 最近高频问题是什么
→ 哪些问题最影响提分
→ 今天 / 本周应该练什么
→ 练完后是否改善
```

---

# 三、v4.0 最重要的 6 个重构方向

## 1. 增加学生画像层：`profile.json`

这是 v4.0 的第一优先级。

新增：

```text
~/.ielts/profile.json
```

内容示例：

```json
{
  "exam_type": "academic",
  "target": {
    "overall": 7.0,
    "listening": 7.0,
    "reading": 7.0,
    "writing": 6.5,
    "speaking": 6.5
  },
  "current": {
    "listening": 6.5,
    "reading": 6.5,
    "writing": 6.0,
    "speaking": 6.0
  },
  "exam_date": "2026-08-15",
  "weekly_hours": 10,
  "language": "zh"
}
```

配套新增脚本：

```text
shared/scripts/profile.py
```

支持：

```bash
python shared/scripts/profile.py init
python shared/scripts/profile.py show
python shared/scripts/profile.py update --target-writing 6.5
```

有了 profile 后，计划就可以从“错误驱动”升级成“目标 + 错误双驱动”。

---

## 2. 升级 `IELTS_EVENT` 到 v4 schema

v4.0 不推翻 events.jsonl，继续保留一个主文件：

```text
~/.ielts/events.jsonl
```

但事件结构升级。

### v4 IELTS_EVENT 建议结构

```json
{
  "schema_version": "4.0",
  "event_type": "writing_review",
  "module": "writing",
  "created_at": "2026-05-06T10:30:00Z",

  "source": {
    "exam_type": "academic",
    "task_type": "task2_opinion",
    "material": "user_provided",
    "prompt_provided": true,
    "answer_provided": true
  },

  "score": {
    "overall_range": [6.0, 6.5],
    "confidence": "medium",
    "subscores": {
      "TR": 6,
      "CC": 6,
      "LR": 6,
      "GRA": 6
    }
  },

  "diagnosis": {
    "primary_blocker": "TR",
    "error_tags": ["TR-UNDERDEVELOPED", "LR-COLLOCATION"],
    "evidence": [
      {
        "tag": "TR-UNDERDEVELOPED",
        "quote": "For example, technology is good for students...",
        "reason": "The example is generic and does not explain the result."
      }
    ]
  },

  "actions": {
    "next_actions": [
      "Rewrite body paragraph 2 using claim -> reason -> example -> result."
    ],
    "review_trigger": [
      "Check whether body paragraph 2 includes a consequence sentence."
    ]
  }
}
```

核心升级是把原来的扁平字段变成：

```text
source
score
diagnosis
actions
```

这样后期更容易分析。

---

## 3. 重构错误标签体系：拆成「标签库 + 训练动作库」

v3.1 里 `error-tags.md` 已经很有价值，但 v4.0 应该进一步结构化。

建议拆成：

```text
shared/references/
├── error-tags.md
├── training-actions.md
└── tag-priority.md
```

或者更进一步：

```text
shared/data/
├── error_tags.json
├── training_actions.json
└── tag_priority.json
```

这样 Python 脚本可以直接读取，不需要在 `generate_plan.py` 里硬编码。

例如：

```json
{
  "TR-UNDERDEVELOPED": {
    "module": "writing",
    "score_impact": 5,
    "trainability": 5,
    "meaning": "ideas are relevant but explanation is thin",
    "training_action": "Rewrite one body paragraph using claim -> reason -> example -> result.",
    "success_criteria": "One rewritten paragraph with clear reason, example, and consequence."
  }
}
```

这样未来新增标签，只改 JSON，不改脚本。

---

## 4. 升级 `generate_plan.py` 为真正的计划引擎

v3.1 的计划逻辑是：

```text
高频错误标签 → 今日任务
```

v4.0 应该变成：

```text
学生目标
+ 当前分数
+ 考试倒计时
+ 高频错误
+ 最近练习量
+ 标签优先级
→ 今日计划 / 本周计划
```

新增：

```text
shared/scripts/plan.py
```

支持：

```bash
python shared/scripts/plan.py today --minutes 90
python shared/scripts/plan.py week --hours 10
python shared/scripts/plan.py gap
```

输出：

```markdown
# Today's IELTS Plan

Target: Overall 7.0, Writing 6.5
Exam date: 2026-08-15
Main gap: Writing +0.5, Reading +0.5

1. Writing - Body paragraph rewrite, 35 min
   Reason: TR-UNDERDEVELOPED appeared in 3 recent writing records and directly limits TR to around 6.
   Success criteria: Rewrite one paragraph with claim → reason → example → result.

2. Reading - T/F/NG evidence drill, 25 min
   Reason: READING-TFNG-NG-CONFUSION is the highest-frequency reading issue.
   Success criteria: 10 questions with evidence line and NG/F classification.

3. Vocab - Collocation repair, 15 min
   Reason: LR-COLLOCATION appeared in the last 2 writing reviews.
   Success criteria: 5 corrected collocations with original sentences.
```

---

## 5. 内容库升级：四科从“基本流程”变成“专项训练库”

这是 v4.0 的内容大升级。

建议新增或扩展：

```text
shared/references/
├── writing-band-descriptors.md
├── writing-task1-workflows.md
├── writing-task2-workflows.md
├── reading-question-types.md
├── listening-question-types.md
├── speaking-part-frameworks.md
├── vocab-task-bank.md
└── scoring-confidence.md
```

每个模块都要更像专业老师。

### 写作 v4 内容升级

重点加：

* Task 2 五大题型：opinion / discussion / advantages-disadvantages / problem-solution / two-part
* Task 1 图表类型：line / bar / pie / table / map / process / mixed charts
* Band 5 / 6 / 7 / 8 差异
* 评分置信度规则
* 范文不是默认输出，优先输出「可重写任务」

### 阅读 v4 内容升级

重点加：

* 每种题型的做题流程
* T/F/NG 决策树
* Matching Headings 段落功能判断
* Multiple Choice 干扰项类型
* Summary Completion 定位 + 词性判断
* 错题记录字段

### 听力 v4 内容升级

重点加：

* Section 1-4 专项策略
* distractor 信号库
* number/date/address 训练
* map labelling 方向词
* Section 3 opinion shift
* 精听复盘模板

### 口语 v4 内容升级

重点加：

* Part 1：短答扩展
* Part 2：素材复用但不背答案
* Part 3：抽象推理
* chunking / stress words
* self-recording feedback template

### 词汇 v4 内容升级

重点加：

* safe / unsafe synonym
* collocation bank
* task use case
* reading paraphrase recognition
* listening spelling list
* speaking natural chunks

---

## 6. 新增文本版 Dashboard / 周报，不急着做 React

v4.0 可以先做「文本 Dashboard」，不要一上来做 React。

新增脚本：

```text
shared/scripts/report.py
```

支持：

```bash
python shared/scripts/report.py weekly
python shared/scripts/report.py dashboard
```

输出：

```markdown
# IELTS Dashboard

## Score signals
- Writing: 6.0-6.5, medium confidence
- Reading: not enough score data
- Listening: not enough score data
- Speaking: not enough score data

## Activity
- Writing events: 5
- Reading events: 8
- Listening events: 4
- Speaking events: 2
- Vocab events: 12

## Top blockers
1. TR-UNDERDEVELOPED - 4 records
2. READING-TFNG-NG-CONFUSION - 3 records
3. LR-COLLOCATION - 3 records

## This week’s focus
1. Writing body paragraph development
2. Reading T/F/NG evidence discipline
3. Collocation repair
```

React Dashboard 可以放到 v4.1 或 v5.0。
v4.0 先把数据和报告做扎实。

---

# 四、v4.0 建议目录结构

## Claude Code 版

```text
ielts-claude-skills-v4/
├── ielts/
├── ielts-diagnosis/
├── ielts-writing/
├── ielts-reading/
├── ielts-listening/
├── ielts-speaking/
├── ielts-vocab/
├── shared/
│   ├── data/
│   │   ├── error_tags.json
│   │   ├── training_actions.json
│   │   └── tag_priority.json
│   ├── references/
│   │   ├── ielts-event-v4.md
│   │   ├── learner-profile.md
│   │   ├── scoring-confidence.md
│   │   ├── writing-band-descriptors.md
│   │   ├── writing-task1-workflows.md
│   │   ├── writing-task2-workflows.md
│   │   ├── reading-question-types.md
│   │   ├── listening-question-types.md
│   │   ├── speaking-part-frameworks.md
│   │   └── vocab-task-bank.md
│   ├── scripts/
│   │   ├── init_store.py
│   │   ├── profile.py
│   │   ├── save_event.py
│   │   ├── plan.py
│   │   ├── report.py
│   │   ├── export_events.py
│   │   └── validate_store.py
│   └── templates/
│       ├── writing-review-template.md
│       ├── mistake-card-template.md
│       ├── daily-plan-template.md
│       └── weekly-report-template.md
├── README.md
└── LICENSE
```

---

## ChatGPT 版

```text
ielts-chatgpt-skills-v4/
├── ielts.zip
├── ielts-diagnosis.zip
├── ielts-writing.zip
├── ielts-reading.zip
├── ielts-listening.zip
├── ielts-speaking.zip
└── ielts-vocab.zip
```

ChatGPT 版不依赖本地脚本，但每个 Skill 都应该支持：

```text
1. 正常教学反馈
2. IELTS_EVENT v4 输出
3. 可复制学习记录
4. 用户粘贴多条 IELTS_EVENT 后生成计划或周报
```

---

# 五、v4.0 实施方案

我建议分 5 个阶段做，不要一次性乱改。

---

## Phase 1：数据层升级

目标：让系统知道“学生是谁、目标是什么、历史记录是什么”。

交付内容：

```text
~/.ielts/profile.json
~/.ielts/events.jsonl
~/.ielts/config.json
```

新增脚本：

```text
profile.py
validate_store.py
export_events.py
```

改造脚本：

```text
init_store.py
save_event.py
```

重点：

* `init_store.py` 初始化 profile/config/events
* `profile.py` 管理目标分、当前分、考试日期、学习时间
* `save_event.py` 支持 v3.1 事件兼容保存
* `validate_store.py` 检查 events.jsonl 是否损坏
* `export_events.py` 导出 JSONL / Markdown

---

## Phase 2：IELTS_EVENT v4 升级

目标：让每条记录更适合分析。

交付内容：

```text
shared/references/ielts-event-v4.md
shared/templates/event-template.md
```

改造所有 Skill 的输出规则：

* writing_review
* reading_mistake
* listening_mistake
* speaking_practice
* vocab_item
* diagnosis
* daily_plan
* weekly_report

兼容策略：

* v4 脚本能读取 v3.1 的旧事件
* 新事件写入 `schema_version: "4.0"`
* 旧字段不强制迁移，但 report/plan 可以兼容读取

---

## Phase 3：内容库升级

目标：让四科模块真正变专业。

优先顺序：

1. 写作
2. 阅读
3. 听力
4. 口语
5. 词汇

新增参考文件：

```text
writing-band-descriptors.md
writing-task1-workflows.md
writing-task2-workflows.md
reading-question-types.md
listening-question-types.md
speaking-part-frameworks.md
vocab-task-bank.md
scoring-confidence.md
```

改造每个 Skill：

* `SKILL.md` 继续保持短
* 详细教学内容放 references
* 输出模板统一
* 每次重大反馈必须输出 IELTS_EVENT v4

---

## Phase 4：计划与报告引擎升级

目标：从“标签统计”升级为“目标驱动计划”。

替换或升级：

```text
generate_plan.py → plan.py
summarize_events.py → report.py
```

新增能力：

```bash
python shared/scripts/plan.py today --minutes 90
python shared/scripts/plan.py week --hours 10
python shared/scripts/plan.py gap

python shared/scripts/report.py summary
python shared/scripts/report.py weekly
python shared/scripts/report.py dashboard
```

核心逻辑：

```text
priority =
目标分差距
× 最近程度
× 高频程度
× 分数影响
× 可训练性
× 考试临近程度
```

---

## Phase 5：双平台打包与测试

目标：同时交付 Claude 版和 ChatGPT 版。

交付：

```text
ielts-claude-skills-v4.zip
ielts-chatgpt-individual-skills-v4.zip
```

测试内容：

* Claude 版 7 个 Skill validator 通过
* ChatGPT 版 7 个 Skill validator 通过
* 本地脚本能初始化、保存、报告、计划
* v3.1 事件能被 v4 脚本读取
* ChatGPT 版每个 Skill 能输出合法 IELTS_EVENT v4

---

# 六、v4.0 应该做什么，不做什么

## v4.0 应该做

| 模块                | 是否做 | 原因       |
| ----------------- | --: | -------- |
| 学生画像 profile      |   ✅ | 个性化计划的基础 |
| IELTS_EVENT v4    |   ✅ | 数据分析基础   |
| 错误标签 JSON 化       |   ✅ | 让脚本可扩展   |
| 写作内容库升级           |   ✅ | 最高价值模块   |
| 阅读 / 听力题型库        |   ✅ | 提升专业度    |
| 今日 / 周计划引擎        |   ✅ | 用户体感最强   |
| 文本 Dashboard      |   ✅ | 性价比高     |
| export / validate |   ✅ | 数据安全基础   |

## v4.0 暂时不做

| 模块              | 暂不做原因                          |
| --------------- | ------------------------------ |
| React Dashboard | 先把数据和报告打稳，React 可放 v4.1        |
| Claude 状态栏      | 锦上添花，不是核心学习闭环                  |
| 复杂数据库           | events.jsonl + profile.json 足够 |
| 完整 SRS 算法       | v4 先做 task-based vocab record  |
| 自动迁移系统          | 先做兼容读取，正式迁移可 v4.1              |
| 真题内容内置          | 避免版权风险，只记录来源和题号                |

---

# 七、v4.0 成功标准

v4.0 做完后，应该达到这个效果：

### 用户第一次使用时

系统能问最少的问题建立 profile：

```text
你考 A 类还是 G 类？
目标分和小分要求？
目前四科大概多少？
考试日期？
每周能学多久？
```

### 用户批改作文后

系统能输出：

```text
估分区间
四项小分
证据
错误标签
重写任务
IELTS_EVENT v4
```

Claude 版还能自动保存。

### 用户问“今天练什么”

系统能基于：

```text
目标分
考试日期
历史错误
最近练习量
```

生成 2-3 个高价值任务。

### 用户问“这周怎么样”

系统能输出：

```text
练了多少
高频错误是什么
哪些问题改善了
下周重点是什么
```

这就是一个真正的 IELTS AI Coach，而不是一组提示词。

---

# 八、我建议的 v4.0 重构优先级

最终优先级如下：

```text
P0：profile.json + IELTS_EVENT v4
P1：plan.py + report.py
P2：写作内容库深度升级
P3：阅读 / 听力题型库升级
P4：口语 / 词汇任务化升级
P5：双平台打包与兼容测试
```

我的建议是：**v4.0 不要主打 Dashboard，主打“目标驱动 + 内容专业化 + 数据可分析”。**

一句话概括：

> v3.1 是“能记录错误并生成任务”；v4.0 要变成“知道学生目标，并能基于目标和历史错误持续安排训练”。




可以继续优化。你这版 v4 架构已经比较成熟，但我会重点优化 **“可维护性、可验证性、跨平台适配、数据安全、教学内容加载效率”** 这 5 个方面。

你现在的结构已经能支撑 v4.0，但还可以从“能用”升级到“长期可迭代”。

---

# 一、当前 v4 结构的总体评价

你现在的设计是：

```text
7 个 Skill + shared/data + shared/references + shared/scripts + shared/templates
```

这是一个合理的 v4 主体结构。

优点很明显：

* Skill 边界清楚：写作、阅读、听力、口语、词汇、诊断、路由。
* 公共能力集中：`shared/` 统一放数据、脚本、模板、参考资料。
* 已经具备本地学习系统雏形：profile、event、plan、report、validate。
* 没有过早引入 React Dashboard，复杂度可控。

但它还有几个隐患：

1. **缺少 schema 层**：你有 `ielts-event-v4.md`，但没有机器可校验的 schema。
2. **缺少测试层**：脚本能不能长期稳定运行，靠人工测试不够。
3. **缺少版本迁移层**：v3.1 到 v4.0 的数据结构变化需要兼容。
4. **`shared/` 依赖可能影响 ChatGPT 单 Skill 打包**。
5. **references 可能逐渐变大，需要进一步模块化加载。**

---

# 二、我建议继续优化的 8 个点

## 1. 增加 `shared/schemas/`

这是我认为最应该补的。

你现在有：

```text
shared/references/ielts-event-v4.md
shared/references/learner-profile.md
```

但这些是给人和模型看的，不是给脚本校验的。

建议新增：

```text
shared/schemas/
├── ielts-event.schema.json
├── learner-profile.schema.json
├── config.schema.json
├── error-tags.schema.json
└── training-actions.schema.json
```

这样 `validate_store.py` 就不是简单检查 JSON 能不能读取，而是能检查：

* `schema_version` 是否存在
* `event_type` 是否合法
* `module` 是否在 writing / reading / listening / speaking / vocab / diagnosis 中
* `score.confidence` 是否只能是 high / medium / low
* `error_tags` 是否在 `error_tags.json` 中存在
* profile 里目标分是否是合法 IELTS 分数：0-9，允许 0.5 分

这一步很重要，因为 v4 以后数据会越来越多。
**没有 schema，数据越多越乱；有 schema，系统才可持续。**

---

## 2. 增加 `shared/migrations/`

v3.1 已经产生过旧版事件，v4.0 的 event schema 会变化。
所以需要迁移层。

建议新增：

```text
shared/migrations/
├── migrate_v3_1_to_v4.py
└── MIGRATIONS.md
```

支持：

```bash
python shared/migrations/migrate_v3_1_to_v4.py --dry-run
python shared/migrations/migrate_v3_1_to_v4.py --apply
```

迁移原则：

* 不直接覆盖原始 `events.jsonl`
* 先备份到 `~/.ielts/backups/`
* 能迁移的字段迁移
* 不能迁移的字段保留到 `legacy`
* 输出迁移报告

例如：

```json
{
  "schema_version": "4.0",
  "legacy": {
    "original_schema_version": "3.1",
    "raw_event": {}
  }
}
```

这样 v4 不会破坏 v3.1 用户已有数据。

---

## 3. 增加 `shared/tests/` 和 `shared/fixtures/`

你现在有脚本，但没有测试目录。
大版本升级后，必须加测试，否则后续每次改脚本都会有风险。

建议新增：

```text
shared/tests/
├── test_save_event.py
├── test_profile.py
├── test_plan.py
├── test_report.py
└── test_validate_store.py

shared/fixtures/
├── sample_profile.json
├── sample_events_v3_1.jsonl
├── sample_events_v4.jsonl
├── broken_events.jsonl
└── empty_store/
```

测试重点：

* 空数据时是否优雅提示
* event 缺字段时是否报错清楚
* v3.1 event 是否能兼容读取
* 高频错误统计是否正确
* 今日计划是否能按优先级排序
* profile 缺考试日期时是否降级处理

这会让 v4 更像一个稳定产品，而不是一次性脚本集合。

---

## 4. 增加统一 CLI：`ielts.py`

现在脚本很多：

```text
init_store.py
profile.py
save_event.py
plan.py
report.py
export_events.py
validate_store.py
```

对用户来说，命令会分散。

可以保留这些脚本，但新增一个统一入口：

```text
shared/scripts/ielts.py
```

支持：

```bash
python shared/scripts/ielts.py init
python shared/scripts/ielts.py profile show
python shared/scripts/ielts.py profile update
python shared/scripts/ielts.py save event.json
python shared/scripts/ielts.py plan today
python shared/scripts/ielts.py plan week
python shared/scripts/ielts.py report weekly
python shared/scripts/ielts.py validate
python shared/scripts/ielts.py export markdown
```

这样 README 可以更简单，Claude Skill 调用脚本也更稳定。

原来的脚本可以作为模块保留：

```text
shared/scripts/
├── ielts.py
├── lib/
│   ├── store.py
│   ├── events.py
│   ├── profile_store.py
│   ├── planner.py
│   └── reporter.py
```

这会让代码更干净。

---

## 5. 增加 `shared/lib/`，避免脚本重复逻辑

现在如果所有逻辑都写在独立脚本里，后续很容易重复：

* 读取 events
* 读取 profile
* 解析日期
* 统计 error tags
* 输出 Markdown
* 校验 score

建议新增：

```text
shared/scripts/lib/
├── __init__.py
├── paths.py
├── store.py
├── schema.py
├── events.py
├── profile.py
├── planner.py
├── reporter.py
└── markdown.py
```

各脚本只做命令入口，核心逻辑放 lib。

例如：

```text
plan.py      → 调用 lib.planner
report.py    → 调用 lib.reporter
save_event.py → 调用 lib.events
```

这会显著提升可维护性。

---

## 6. 优化 `shared/references/` 的组织方式

你现在的 references 全部放在 shared 下：

```text
shared/references/
├── writing-band-descriptors.md
├── writing-task1-workflows.md
├── writing-task2-workflows.md
...
```

这个结构可以用，但长期会有一个问题：

**每个 Skill 可能需要跨目录读取 shared reference。**

Claude Code 版可能没问题，但 ChatGPT 单 Skill 打包时，`shared/` 不一定能被单个 Skill 自动包含。
所以我建议加一个“双层引用策略”。

### Claude 版保留 shared

```text
shared/references/
```

作为唯一主版本。

### 每个 Skill 增加轻量索引

例如：

```text
ielts-writing/references/
└── reference-index.md
```

内容写：

```markdown
For writing tasks, consult these shared references when available:

- ../../shared/references/writing-band-descriptors.md
- ../../shared/references/writing-task1-workflows.md
- ../../shared/references/writing-task2-workflows.md
- ../../shared/references/scoring-confidence.md
```

ChatGPT 打包时，则把相关 shared references 复制进该 Skill：

```text
chatgpt/ielts-writing/
├── SKILL.md
├── agents/openai.yaml
└── references/
    ├── writing-band-descriptors.md
    ├── writing-task1-workflows.md
    ├── writing-task2-workflows.md
    └── scoring-confidence.md
```

这样可以做到：

* Claude 版不重复
* ChatGPT 版能独立上传
* 两边内容来源一致

---

## 7. 增加 `shared/policies/` 或 `shared/references/data-privacy.md`

v4 开始记录用户学习数据，必须补隐私和数据说明。

建议新增：

```text
shared/references/data-privacy.md
```

写清楚：

* Claude 版数据默认保存在本地 `~/.ielts/`
* 不自动上传云端
* 用户可以导出、删除、备份
* ChatGPT 版不会自动写入本地文件
* 不建议保存护照号、准考证号等敏感信息
* 作文和口语内容可能包含个人经历，用户应自行决定是否记录

同时脚本可增加：

```bash
python shared/scripts/ielts.py store delete
python shared/scripts/ielts.py store path
```

这会让产品更专业。

---

## 8. 增加 `CHANGELOG.md` 和 `VERSION`

大版本必须有版本管理。

建议新增：

```text
VERSION
CHANGELOG.md
```

`VERSION`：

```text
4.0.0
```

`CHANGELOG.md`：

```markdown
# Changelog

## 4.0.0
- Added learner profile
- Upgraded IELTS_EVENT schema to v4
- Added planning and reporting engine
- Added structured error tag data
- Added score confidence rules
```

同时 `~/.ielts/config.json` 里也应该保存：

```json
{
  "app_version": "4.0.0",
  "schema_version": "4.0",
  "created_at": "..."
}
```

这对后续 v4.1、v5.0 很重要。

---

# 三、我建议优化后的 v4 结构

我会把你的结构升级成这样：

```text
ielts-claude-skills-v4/
├── ielts/
├── ielts-diagnosis/
├── ielts-writing/
├── ielts-reading/
├── ielts-listening/
├── ielts-speaking/
├── ielts-vocab/
│
├── shared/
│   ├── data/
│   │   ├── error_tags.json
│   │   ├── training_actions.json
│   │   └── tag_priority.json
│   │
│   ├── schemas/
│   │   ├── ielts-event.schema.json
│   │   ├── learner-profile.schema.json
│   │   ├── config.schema.json
│   │   ├── error-tags.schema.json
│   │   └── training-actions.schema.json
│   │
│   ├── references/
│   │   ├── ielts-event-v4.md
│   │   ├── learner-profile.md
│   │   ├── scoring-confidence.md
│   │   ├── data-privacy.md
│   │   ├── writing-band-descriptors.md
│   │   ├── writing-task1-workflows.md
│   │   ├── writing-task2-workflows.md
│   │   ├── reading-question-types.md
│   │   ├── listening-question-types.md
│   │   ├── speaking-part-frameworks.md
│   │   └── vocab-task-bank.md
│   │
│   ├── scripts/
│   │   ├── ielts.py
│   │   ├── init_store.py
│   │   ├── profile.py
│   │   ├── save_event.py
│   │   ├── plan.py
│   │   ├── report.py
│   │   ├── export_events.py
│   │   ├── validate_store.py
│   │   └── lib/
│   │       ├── paths.py
│   │       ├── store.py
│   │       ├── schema.py
│   │       ├── events.py
│   │       ├── profile_store.py
│   │       ├── planner.py
│   │       ├── reporter.py
│   │       └── markdown.py
│   │
│   ├── migrations/
│   │   ├── migrate_v3_1_to_v4.py
│   │   └── MIGRATIONS.md
│   │
│   ├── templates/
│   │   ├── writing-review-template.md
│   │   ├── mistake-card-template.md
│   │   ├── daily-plan-template.md
│   │   ├── weekly-report-template.md
│   │   └── event-block-template.md
│   │
│   ├── fixtures/
│   │   ├── sample_profile.json
│   │   ├── sample_events_v3_1.jsonl
│   │   ├── sample_events_v4.jsonl
│   │   └── broken_events.jsonl
│   │
│   └── tests/
│       ├── test_profile.py
│       ├── test_save_event.py
│       ├── test_plan.py
│       ├── test_report.py
│       └── test_validate_store.py
│
├── README.md
├── CHANGELOG.md
├── VERSION
└── LICENSE
```

---

# 四、哪些优化值得现在做，哪些可以放后面

## v4.0 现在就该做

| 优化                             | 优先级 | 原因           |
| ------------------------------ | --: | ------------ |
| `shared/schemas/`              |  P0 | 数据稳定性的基础     |
| `profile.json` + `config.json` |  P0 | 个性化计划基础      |
| `ielts.py` 统一 CLI              |  P1 | 用户体验和脚本调用更简单 |
| `shared/lib/`                  |  P1 | 避免脚本越写越乱     |
| `migrate_v3_1_to_v4.py`        |  P1 | 保护旧数据        |
| `fixtures/` + 基础测试             |  P1 | 防止大版本不稳定     |
| `data-privacy.md`              |  P2 | 本地数据产品需要     |
| `CHANGELOG.md` + `VERSION`     |  P2 | 版本可维护        |

## v4.1 再做

| 优化                    | 原因                 |
| --------------------- | ------------------ |
| React Dashboard       | 等文本报告稳定后再做         |
| Claude 状态栏            | 锦上添花               |
| backup / restore 完整工具 | 可以先用 export 代替     |
| 更复杂 SRS 词汇算法          | 先把 vocab event 记录好 |
| 自动生成图表                | 数据积累后更有价值          |

---

# 五、我对这版 v4 的最终建议

你现在这版 v4 架构已经方向正确。
真正要继续优化的不是再加新 Skill，而是补上 **工程化底座**：

```text
schemas
tests
migrations
unified CLI
shared lib
privacy/version docs
```

我的建议是：

> v4.0 不要追求炫酷功能，先把它做成“稳定、可验证、可升级”的 IELTS 本地学习系统。

最关键的 3 个优化是：

1. **加 `shared/schemas/`**：让数据可校验。
2. **加 `shared/lib/ + ielts.py`**：让脚本可维护。
3. **加 `migrations/ + fixtures/tests`**：让 v3.1 到 v4.0 可安全升级。

这三件事做好，v4.0 就不只是功能升级，而是一次真正的大版本架构升级。
