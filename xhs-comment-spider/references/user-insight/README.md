# user-insight Skill · 使用手册

> Claude Code 可复用的「用户洞察 + 人群拆解」Agent Skill

## 能干什么

- 📊 **评论/访谈数据 → 九要素结构化洞察报告**（用户洞察画布）
- 👥 **模糊人群标签 → 几个活生生的具体人**（千机塔 8 层拆解）
- 🔗 **端到端模式**：先拆人再分析，一站式产品立项调研

## 安装

### 方式 1：Claude Code 官方路径

```bash
# 从本目录复制到官方 skills 路径
cp -r user-insight-skill ~/.claude/skills/user-insight
```

### 方式 2：通过 symlink（推荐开发中用）

```bash
# Windows PowerShell
New-Item -ItemType SymbolicLink -Path "$HOME\.claude\skills\user-insight" `
    -Target "C:\Users\Administrator\Desktop\windsuff\user-insight-skill"

# macOS / Linux
ln -s /path/to/user-insight-skill ~/.claude/skills/user-insight
```

### 方式 3：OpenClaw / Gemini Extension 兼容

放到以下任一路径即可：
- `~/.agents/skills/user-insight/`
- `~/.codex/skills/user-insight/`
- `~/.gemini/extensions/user-insight/`

---

## 怎么用

### 场景 1：我只有一个人群标签，想看清楚这群人

```
@user-insight 帮我拆解"25-35 岁一线城市有娃职场女性"这个人群
```

Claude 会自动进入 **Mode A（千机塔）**，输出 3~5 个具体人群画像（每个都有名字 + 日常场景 + 8 层塔 + 5W1H）。

### 场景 2：我有一堆小红书评论，想挖痛点和需求

```
@user-insight 分析这份评论文件：./data/coffee-machine-comments.jsonl
   业务目标：新品咖啡机立项
   输出深度：deep
```

Claude 会自动进入 **Mode B（画布九要素）**，输出结构化洞察报告 + 三级推动动作。

### 场景 3：从头到尾完整调研

```
@user-insight 我想调研"母婴市场竞品格局"，已有 300 条小红书评论
```

Claude 会自动进入 **Mode C（端到端）**：
1. 先用千机塔拆出 3~5 类母婴用户
2. 对每类用户做画布分析
3. 最后综合对比 + 落地动作

---

## 输入格式（推荐）

```
【数据来源】
- 小红书评论 300 条，来自 15 篇笔记
- 文件：./data/xhs_comments.jsonl

【业务背景】
- 行业：母婴
- 产品：婴儿湿巾
- 当前阶段：新品立项，需要确定差异化卖点

【洞察目标】
- 核心问题：宝妈买湿巾最在意什么？现有产品什么地方让她们不满？
- 决策场景：下月产品立项会

【输出要求】
- 深度：deep
- 交付对象：产品总监 + 研发负责人
- 字数上限：5000 字内
```

---

## 输出范例

### Mode A 输出（人群画像）

```
🧑 人群 A: 互联网运营小 A
| 层级 | 内容 |
| 1 自然属性 | 女，28 岁 |
| 2 社会属性 | 一线城市互联网运营，月入 1.5-2w |
| 3 消费模式 | 月度美妆预算 2000，拼多多 + 海淘混用 |
| 4 行为场景 | 每天早上出门前 15 分钟化妆，最怕开会油光 |
| 5 生活方式 | 通勤 1 小时，周末健身房 + 咖啡厅 |
| 6 此刻情绪 | 焦虑—刚被提拔，怕脸状态拖后腿 |
| 7 长期情感 | 渴望被看见（但不能太用力） |
| 8 价值观 | 自律即自由，愿意为效率付费 |

5W1H 内容方向：
...
```

### Mode B 输出（洞察报告）

```
## 小结
最关键 3 条发现：
1. 77% 评论吐槽"干得快"（来源：XHS3 等 12 条）
2. "成分焦虑" 成为新痛点（来源：XHS7 高赞评论 234 赞）
3. 【机会人群】月子期新手妈妈，被现有产品全忽略

## 一、用户细分
...

## 二、用户核心需求（按价值金字塔）
...

## 九、本周可执行的 3 个动作
1. 下周产品评审会加入"成分透明度"议题
2. 投放侧重"月子期" 话题 KOL
3. ...
```

---

## 硬性纪律（Claude 必须遵守）

1. **数据驱动**：每条结论必带引用
2. **防幻觉**：数据不足明示"【数据不足】"
3. **真伪需求判别**：五维评分法
4. **正反并陈**：矛盾观点两边都说
5. **本周可执行 3 个动作**：每份报告结尾必须有

---

## 常见问题

### Q: 我没有数据，只有业务问题怎么办？
A: 先用 Mode A 拆人群做假设，然后去 MediaCrawler 抓数据，再用 Mode B 验证假设。

### Q: 报告写得太泛怎么办？
A: 明确告诉 Claude "交付对象是 XX"，例如 "交付对象是工程师" 会让输出更具体；"交付对象是高管" 会让输出更高层。

### Q: Claude 幻觉了怎么办？
A: 本 skill 有强制引用机制，每条结论带来源。如果发现没来源的断言，可以直接问 "XXX 这条的证据在哪里"，Claude 会被迫补证据或删除该断言。

### Q: 能接入 MediaCrawler 的输出吗？
A: 可以。MediaCrawler 的 `filtered_comment.json`（demand/pain/complaint 三桶信号）直接作为 Mode B 的输入即可。

---

## 文件结构

```
user-insight-skill/
├── SKILL.md                       # Claude 入口路由
├── README.md                      # 本文档
├── ARCHITECTURE.md                # 架构设计说明（开发者看）
├── workflows/                     # 三种工作流
│   ├── persona-qianjita.md
│   ├── canvas-insight.md
│   └── full-pipeline.md
├── knowledge/                     # 方法论知识库
│   ├── qianjita-8-layers.md
│   ├── canvas-9-elements.md
│   └── demand-scoring.md
└── templates/                     # 输出模板
    ├── persona-report.md
    ├── insight-canvas.md
    └── handoff-checklist.md
```

## License

MIT
