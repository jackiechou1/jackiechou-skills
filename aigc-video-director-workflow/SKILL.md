---
name: aigc-video-director-workflow
description: "create or audit aigc video director workflow projects from a reference video, screenshots, transcript, creative idea, or existing project folder. use when the user wants to build project structure, write brief files, analyze visual references, define reusable assets, produce storyboard shot lists, record manual generation logs, or validate the five-layer aigc video workflow."
---

# AIGC 视频导演工作流

## 目标与边界
把参考视频、截图、转写文本、创意想法或现有项目目录，整理成一套可执行的五层 AIGC 视频导演项目。
这套 Skill 只负责结构化拆解、资产沉淀、镜头组织、提示词草案和人工生成日志，不负责自动批量调用即梦、可灵、Seedance 等外部生成工具。

```text
00 = 看懂故事
01 = 看懂画面
02 = 沉淀资产
03 = 组织镜头
04 = 人工生成
```

## 标准执行流程
1. 先识别输入类型：`参考视频 / 截图 / 转写文本 / 创意 / 现有项目目录`。
2. 再识别用户要的目标产物：`建项目 / brief / 参考分析 / 资产文件 / shot_list / gen_log / 校验报告`。
3. 如果目标目录不存在，先运行：

```bash
python scripts/create_project_structure.py <project_dir>
```

4. 只进入当前需要的层级，不跨层补写无依据内容：
   - 只有故事输入时，先做 `00_brief`
   - 只有截图输入时，先做 `01_reference_analysis`
   - 只有已确认的角色/场景规律时，才做 `02_asset_bible`
   - 只有角色、场景、参考图 ID 基本齐全时，才做 `03_storyboard`
   - 只有镜头表存在时，才做 `04_manual_generation`
5. 每次新增实体先分配稳定 ID，再写文件或表格：`SH_###`、`CH_###`、`SC_###`、`REF_*`、`STYLE_*`、`GEN_###`。
6. 任何涉及目录结构、xlsx 表头、ID 或跨表引用的改动，完成后都运行：
```bash
python scripts/validate_project.py <project_dir>
```
脚本依赖 `openpyxl`。如果环境缺依赖，就继续交付 markdown 或字段草案，并明确说明脚本暂未执行。
## 入口路由
| 用户诉求 | 先读资源 | 直接产物 |
|---|---|---|
| 创建项目结构 / 生成模板 / 初始化空项目 | `references/directory_schema.md` | 五层目录 + md 模板 + 3 个 xlsx |
| 拆解视频内容 / 生成 brief | `references/workflow_overview.md` `references/markdown_templates.md` | `00_brief/*.md` |
| 分析截图 / 抽帧 / 参考图 | `references/directory_schema.md` `references/markdown_templates.md` `references/id_rules.md` | `frame_tags.xlsx` `image_content_breakdown.md` `aesthetic_rules.md` |
| 做角色资产 / 场景资产 / 风格规则 | `references/markdown_templates.md` `references/id_rules.md` | `02_asset_bible/characters/*.md` `02_asset_bible/scenes/*.md` `style_rules.md` |
| 生成分镜表 / shot list | `references/spreadsheet_schemas.md` `references/id_rules.md` `references/quality_checklists.md` | `03_storyboard/shot_list.xlsx` |
| 记录生成日志 / 复盘 | `references/spreadsheet_schemas.md` `references/quality_checklists.md` | `04_manual_generation/gen_log.xlsx` `review_notes.md` |
| 检查项目完整性 | `references/directory_schema.md` `references/spreadsheet_schemas.md` | `validation_report.md` |

## 分层执行规则
### 00_brief
- 只回答“视频里发生了什么、人物关系是什么、情绪怎么变、哪些内容可复用”。
- 输出优先写到 `video_content_breakdown.md`、`story_structure.md`、`character.md`、`world_notes.md`。
- 不在这一层做截图级别的构图、光线、色彩细拆。
### 01_reference_analysis
- 只分析画面证据，不替代故事判断。
- `frame_tags.xlsx` 至少补齐：`frame_id`、`timestamp`、`frame_path`、`reference_type`。
- 只有 `key_reference_selects/` 里的精选参考图进入下游资产或镜头引用。
### 02_asset_bible
- 只沉淀可复用资产，不收纳全部截图分析。
- 每个角色和场景文件必须写清：`consistency anchor`、`positive prompt block`、`negative prompt block`、`locked elements`、`changeable elements`、`reference images`。
- 风格共性写进 `style_rules.md`，不要分散重复到每个镜头。
### 03_storyboard
- `shot_list.xlsx` 是母表。每一镜至少回答：讲什么、看什么、怎么生成、靠什么保持一致。
- 第一版先补齐必填字段：`shot_id`、`sequence_id`、`duration`、`story_function`、`emotion`、`characters`、`scene`、`subject`、`action`、`reference_frames`、`asset_refs`、`consistency_anchor`、`generation_mode`、`expected_output`、`priority`。
- `characters`、`scene`、`reference_frames`、`asset_refs` 只写 ID，不重复长描述。
### 04_manual_generation
- 只记录人工执行结果，不替用户批量调用外部平台。
- `gen_log.xlsx` 每条记录至少要有：`gen_id`、`shot_id`、`tool`、`mode`、`reference_used`、`prompt_version`、`output_file`、`selected`、`issue`、`fix_strategy`。
- `review_notes.md` 只写复盘结论、问题模式和下一轮修正动作。
## 🔶 CHECKPOINT / 🛑 STOP
- 在从 `00/01` 进入 `02/03` 之前，先汇总已经确认的角色、场景、风格和参考图 ID；缺失项标成“待补充”。
- 在覆盖现有项目文件、批量改表或重排 ID 之前，先列出将被修改的文件与原因，再执行。
- 如果用户输入不足，只交付当前层的可执行初稿，并显式标记“待补充”；不要跨层脑补。
- 如果校验脚本报错，先修复目录、表头、ID 或引用问题，再继续补内容。
## 失败处理与兜底
| 场景 | 处理动作 |
|---|---|
| 只有创意，没有视频或截图 | 只创建项目结构和 `00_brief` 初稿，把剧情细节标成“待补充” |
| 只有截图，没有故事上下文 | 只做 `01_reference_analysis` 和可确认的 `02_asset_bible`，不要推断完整剧情 |
| 现有项目目录已存在用户内容 | 默认保留现有文件，只补缺失文件或新增行；只有用户明确要求时才覆盖 |
| 发现 ID 缺失、重复或跨表引用断裂 | 先修 ID，再写镜头表或生成日志，然后重新校验 |
| `openpyxl` 缺失导致脚本不能跑 | 明确说明脚本未执行，先输出 md 骨架、字段表或待填内容 |
| 用户要求自动批量生成视频 | 不代替外部工具执行；改为输出镜头计划、提示词草案、日志结构和复盘框架 |

## 强约束与反例
- 不创建 `contact_sheets/`、`props/`、`asset_registry.xlsx`。
- 不把所有分析混进一个文件；按五层目录分别落盘。
- 不把全部截图分析沉淀到 `02_asset_bible`。
- 不在 `shot_list.xlsx` 里重复整段角色/场景描述，改用 ID 引用。
- 不写“保持一致”“风格统一”这种空锚点；`consistency_anchor` 必须具体到服装、脸型、光线、材质、镜头语言或色彩约束。
- 不静默跳过校验报错、缺字段、缺 ID、缺引用。

## 输出风格
- 用户要方案时：给层级清晰的工作流和目标产物。
- 用户要模板时：直接给 markdown 骨架，或创建可下载项目目录。
- 用户要填充内容时：按项目层级分块输出，不混写。
- 用户要校验时：直接给 `validation_report.md` 结果和需要修的字段。
## 需要按需读取的资源
- `references/workflow_overview.md`：五层流程和职责。
- `references/directory_schema.md`：最终项目结构和目录用途。
- `references/id_rules.md`：ID 命名和引用规则。
- `references/markdown_templates.md`：所有 md 模板说明。
- `references/spreadsheet_schemas.md`：3 个 xlsx 的 sheet 和字段。
- `references/quality_checklists.md`：各层质量检查标准。
