# 工作流总览

这套工作流服务于 AIGC 视频创作前期、镜头组织和人工生成管理。它不负责一键成片，重点是把项目拆成可追踪、可复用、可校验的五层结构。

## 一句话理解

```text
先看懂故事，再看懂画面，再沉淀资产，再组织镜头，最后人工生成和复盘。
```

## 五层顺序

```text
参考视频 / 截图 / 转写文本 / 创意 / 现有项目目录
        ↓
00_brief：看懂故事
        ↓
01_reference_analysis：看懂画面
        ↓
02_asset_bible：沉淀资产
        ↓
03_storyboard：组织镜头
        ↓
04_manual_generation：人工生成、筛选、复盘
```

## 每层职责

| 层级 | 中文名 | 核心问题 | 核心输入 | 核心产物 |
|---|---|---|---|---|
| 00_brief | 视频故事拆解层 | 这个视频讲什么？ | 视频、转写、创意、剧情说明 | `project_meta.md` `video_content_breakdown.md` `story_logline.md` `story_structure.md` `character.md` `character_design.md` `world_notes.md` |
| 01_reference_analysis | 画面参考拆解层 | 画面里有哪些可复用证据？ | 截图、抽帧、参考图 | `frame_tags.xlsx` `image_content_breakdown.md` `aesthetic_rules.md` |
| 02_asset_bible | 资产沉淀层 | 哪些角色、场景、风格要反复调用？ | 已确认的角色规律、场景规律、精选参考图 | `characters/*.md` `scenes/*.md` `style_rules.md` |
| 03_storyboard | 镜头任务层 | 每一镜怎么生成？ | 故事拆解、资产、参考图、风格规则 | `shot_list.xlsx` |
| 04_manual_generation | 人工生成执行层 | 实际生成结果如何记录和筛选？ | `shot_list.xlsx`、输出结果、人工筛选意见 | `outputs/` `selects/` `gen_log.xlsx` `review_notes.md` |

## 推荐进入方式

### 情况 1：用户给了完整参考视频

1. 先做 `00_brief`
2. 再从视频抽帧进入 `01_reference_analysis`
3. 整理角色、场景、风格进入 `02_asset_bible`
4. 根据故事段落生成 `03_storyboard`
5. 人工逐镜生成并记录 `04_manual_generation`

### 情况 2：用户只给了截图

1. 先做 `01_reference_analysis`
2. 在证据足够时补 `02_asset_bible`
3. 不足以判断剧情时，不直接生成完整 `00_brief` 或 `03_storyboard`

### 情况 3：用户只有创意，没有现成视频

1. 先创建项目结构
2. 先写 `project_meta.md`、`story_logline.md`、`story_structure.md`
3. 没有视觉证据前，`01_reference_analysis` 只保留待补状态
4. `02_asset_bible` 和 `03_storyboard` 只写草案，不写伪装成已确认的细节

### 情况 4：用户已经有项目目录

1. 先读取现有文件和 xlsx
2. 查缺补漏，不默认覆盖
3. 需要重排 ID 或大改表格时，先列出改动面
4. 改完后运行校验脚本

## 分层边界

### 00_brief 做什么

- 讲清故事主线、人物关系、段落功能、情绪变化、可复用模式
- 把“发生了什么”先说清，再讨论“怎么拍得好”

### 00_brief 不做什么

- 不做截图级构图、光线、色彩拆解
- 不把角色视觉细节写成资产定稿

### 01_reference_analysis 做什么

- 记录画面中真实可见的人物、场景、构图、光线、色彩、动作、镜头运动证据
- 从大量截图里筛出少量可复用的精选参考图

### 01_reference_analysis 不做什么

- 不直接把全部截图变成资产文件
- 不在没有故事证据时脑补剧情

### 02_asset_bible 做什么

- 把重复出现的角色、场景、风格，沉淀成稳定可复用资产
- 输出一致性锚点、正向提示词块、负向提示词块、锁定元素、可变化元素

### 02_asset_bible 不做什么

- 不收录所有截图分析
- 不把镜头级指令塞进资产文件

### 03_storyboard 做什么

- 为每一镜定义故事功能、画面主体、动作、参考图、资产引用、提示词草案和生成方式
- 用 `shot_id` 串联镜头执行

### 03_storyboard 不做什么

- 不重复粘贴整段角色或场景描述
- 不用“保持一致”这种空话替代具体锚点

### 04_manual_generation 做什么

- 记录每轮生成、问题类型、入选结果和下一轮修正动作
- 沉淀不同工具在不同镜头类型下的表现

### 04_manual_generation 不做什么

- 不代替外部平台自动批量执行生成
- 不把日志写成纯感受总结，必须能回到下一轮动作

## 关键检查点

- 从 `00_brief` 进入 `03_storyboard` 前，先确认角色、场景、风格和参考图 ID 是否基本齐全
- 批量新增或修改 ID 前，先确认命名规则和引用范围
- 改完 xlsx 字段、sheet、表头、ID 后，必须重新校验
- 用户输入不足时，只交付当前层草案，显式标出“待补充”

## 常见错误

- 看到截图就直接写完整故事
- 把所有分析塞进一个 markdown
- 角色、场景、参考图没有稳定 ID
- `shot_list.xlsx` 写成长篇文档，字段没有落回结构化列
- `gen_log.xlsx` 只记工具名，不记问题和修正策略

## 交付原则

- 面向人的分析文档优先使用中文
- xlsx 字段名保持英文 snake_case
- 所有镜头、角色、场景、参考图、风格和生成记录必须能互相引用
- 任何“已确认”内容都应能追溯到视频、截图或上游文件
