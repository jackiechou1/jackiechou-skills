# Markdown 模板说明

所有面向人的分析文档优先使用中文。模板文件位于 `assets/templates/`，创建项目时会复制到目标目录。

## 使用原则

- 模板是“生产骨架”，不是装饰性文档
- 能写成结构化字段的，优先写成字段
- 需要长文本判断的，再写段落说明
- 明确区分“已确认”和“待补充”
- 不把多个层级的内容混进同一份 markdown

## 00_brief 模板

### `project_meta.md`

用途：

- 定义项目目标、范围、输出规格、工具计划、版本和风险

适合填写的内容：

- 目标平台
- 输出比例
- 成片时长
- 项目类型
- 使用边界
- 当前阶段状态

### `video_content_breakdown.md`

用途：

- 逐段记录视频里发生了什么

适合填写的内容：

- 每段时间范围
- 事件
- 人物
- 场景
- 信息增量
- 情绪变化
- 可复用和可改编内容

### `story_logline.md`

用途：

- 用一句话概括故事

适合填写的内容：

- 主角
- 处境
- 目标
- 阻碍
- 结果或情绪落点

### `story_structure.md`

用途：

- 记录故事结构、节奏、转折和叙事方法

适合填写的内容：

- 开场
- 诱发事件
- 冲突
- 转折
- 高潮
- 结尾
- 每段节奏功能

### `character.md`

用途：

- 汇总人物功能、关系、关键动作和情绪

适合填写的内容：

- 人物 ID
- 戏剧功能
- 与主角关系
- 关键动作
- 关键情绪
- 关系变化

### `character_design.md`

用途：

- 把人物视觉识别信息写清，供下游资产和提示词使用

适合填写的内容：

- 年龄感
- 脸型
- 发型
- 服装系统
- 标志物
- 常见动作与表情
- 必须保持一致的元素

### `world_notes.md`

用途：

- 记录世界观、场景基调、光线、色彩、材质和环境气质

适合填写的内容：

- 时间背景
- 空间类型
- 场景气质
- 光色规则
- 材质和天气感

## 01_reference_analysis 模板

### `image_content_breakdown.md`

用途：

- 拆解画面中的人物、场景、构图、光线、色彩、动作和运动规律

适合填写的内容：

- 角色视觉证据
- 场景空间证据
- 构图和机位模式
- 光色规律
- 关键参考图用途

### `aesthetic_rules.md`

用途：

- 把散落在截图中的视觉规律，归纳成可执行规则和生成约束

适合填写的内容：

- 气质关键词
- 色彩规则
- 光线规则
- 构图规则
- 材质和空气感
- 正向和负向约束

## 02_asset_bible 模板

### `character_asset.md`

每个角色资产文件都应包含：

```text
角色 ID
角色功能
视觉身份
服装系统
表情与动作
reference images
consistency anchor
positive prompt block
negative prompt block
locked elements
changeable elements
```

### `scene_asset.md`

每个场景资产文件都应包含：

```text
场景 ID
空间结构
视觉特征
reference images
consistency anchor
positive prompt block
negative prompt block
locked elements
changeable elements
```

### `style_rules.md`

用途：

- 记录全片或局部段落可复用的风格共性

必须包含：

```text
STYLE_* ID
适用范围
global positive prompt block
global negative prompt block
locked elements
changeable elements
reference images
```

## 04_manual_generation 模板

### `review_notes.md`

用途：

- 汇总人工生成经验、失败类型、工具表现和下一轮动作

适合填写的内容：

- 本轮覆盖镜头
- 主要问题模式
- 哪些参考图组合有效
- 哪种提示词结构成功率高
- 哪些镜头要重做

## 模板填写要求

- 字段名不要改成别的表达
- 需要重复引用的实体优先写 ID
- 负向提示词和禁止偏离项要写具体，不写空话
- 没有依据的内容标为“待补充”
