# 项目目录结构

使用以下最终结构。不要新增 `contact_sheets/`、`props/`、`asset_registry.xlsx`。

```text
project/
├── 00_brief/
│   ├── raw_video/
│   ├── project_meta.md
│   ├── video_content_breakdown.md
│   ├── story_logline.md
│   ├── story_structure.md
│   ├── character.md
│   ├── character_design.md
│   └── world_notes.md
│
├── 01_reference_analysis/
│   ├── extracted_frames/
│   ├── key_reference_selects/
│   │   ├── character/
│   │   ├── scene/
│   │   ├── composition/
│   │   ├── lighting/
│   │   ├── color/
│   │   └── motion/
│   ├── frame_tags.xlsx
│   ├── image_content_breakdown.md
│   └── aesthetic_rules.md
│
├── 02_asset_bible/
│   ├── characters/
│   ├── scenes/
│   └── style_rules.md
│
├── 03_storyboard/
│   ├── shot_list.xlsx
│   └── keyframes/
│
└── 04_manual_generation/
    ├── outputs/
    ├── selects/
    ├── gen_log.xlsx
    └── review_notes.md
```

## 目录使用原则

- 一个目录只负责一类信息，不跨层混存
- 结构化表格留在 xlsx，长文本判断留在 markdown
- 下游文件优先引用上游 ID，不复制上游长文本
- 生成结果与分析文件分开存放

## 目录说明

### `00_brief/`

用途：保存故事层、人物层、世界观层分析。

建议放入：

- 源视频
- 转写文本
- 原始创意说明
- 项目总览和故事拆解文档

不要放入：

- 大量截图
- 最终镜头生成结果
- 角色/场景资产定稿

关键文件：

- `project_meta.md`：项目边界、目标平台、输出规格、工具计划
- `video_content_breakdown.md`：逐段发生了什么
- `story_logline.md`：一句话梗概与主题
- `story_structure.md`：结构与节奏
- `character.md`：人物功能和关系
- `character_design.md`：人物视觉控制信息
- `world_notes.md`：世界与场景基调

### `01_reference_analysis/`

用途：保存画面证据、抽帧分析和精选参考图。

建议放入：

- 原始抽帧
- 按用途分类的精选参考图
- 画面规律分析
- `frame_tags.xlsx`

不要放入：

- 角色和场景最终资产定稿
- 所有生成输出

子目录含义：

- `extracted_frames/`：原始抽帧，可多、可杂、可不完全使用
- `key_reference_selects/character/`：角色正脸、全身、服装、表情、动作参考
- `key_reference_selects/scene/`：空间和环境参考
- `key_reference_selects/composition/`：构图和景别参考
- `key_reference_selects/lighting/`：光向、光比、氛围参考
- `key_reference_selects/color/`：配色和色彩秩序参考
- `key_reference_selects/motion/`：动作姿态和运动参考

### `02_asset_bible/`

用途：保存最终可复用资产。

建议放入：

- 每个角色的资产文件
- 每个场景的资产文件
- 全局或局部风格规则

不要放入：

- 未筛选的大量截图
- 每个镜头的临时提示词

说明：

- `characters/` 里的文件建议以 `CH_###_name.md` 命名
- `scenes/` 里的文件建议以 `SC_###_name.md` 命名
- `style_rules.md` 负责全局或段落级风格共性

### `03_storyboard/`

用途：保存镜头任务设计。

建议放入：

- `shot_list.xlsx`
- 每镜关键帧

不要放入：

- 长篇故事分析
- 原始角色资产全文

说明：

- `shot_list.xlsx` 是镜头母表
- `keyframes/` 可为空，只有需要补局部关键帧时才使用

### `04_manual_generation/`

用途：保存人工生成结果、入选结果和复盘记录。

建议放入：

- 每轮图像、视频输出
- 最终入选版本
- `gen_log.xlsx`
- `review_notes.md`

建议组织方式：

```text
04_manual_generation/
├── outputs/
│   ├── SH_001/
│   ├── SH_002/
│   └── ...
├── selects/
│   ├── SH_001_final.png
│   ├── SH_002_final.mp4
│   └── ...
```

## 新建项目后的最低完成度

一个“可继续工作”的空项目至少应包含：

- 五层目录
- 3 个核心 xlsx
- 所有基础模板 md
- 可用的 `validation_report.md` 生成能力

## 校验提醒

只要改动了目录、表头、ID 或跨表引用，就应该重新运行：

```bash
python scripts/validate_project.py <project_dir>
```
