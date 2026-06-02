# 表格结构说明

这套工作流使用 3 个核心 xlsx：

```text
01_reference_analysis/frame_tags.xlsx
03_storyboard/shot_list.xlsx
04_manual_generation/gen_log.xlsx
```

表头字段使用英文 snake_case，单元格内容可以中文填写。

## 使用原则

- 不改动既有表头名称
- 同一列只存同一类信息
- 多个 ID 用分号分隔
- 先补必填列，再补增强列
- 表内文本服务于后续筛选、复用和校验

## `frame_tags.xlsx`

用途：把抽帧和精选参考图结构化，供下游筛选和引用。

### `frames` sheet

| 字段 | 用途 | 填写建议 |
|---|---|---|
| `frame_id` | 参考帧 ID，如 `REF_CH_001` | 精选参考图必须有稳定 ID |
| `timestamp` | 原视频时间点 | 写 `00:00:03.200` 这类可追溯格式 |
| `frame_path` | 文件路径 | 指向实际图片 |
| `reference_level` | `raw` 或 `selected` | 未筛选写 `raw`，精选写 `selected` |
| `reference_type` | `character/scene/composition/lighting/color/motion/style` | 一帧优先写主用途 |
| `characters` | 对应角色 ID | 多个角色用分号分隔 |
| `scene` | 对应场景 ID | 未确定可留空 |
| `shot_size` | 景别 | 例：`wide` `close_up` |
| `composition` | 构图 | 例：centered、rule_of_thirds |
| `camera_angle` | 机位角度 | 例：eye_level、low_angle |
| `camera_motion` | 镜头运动 | 静帧可写 `static` |
| `action` | 动作 | 写主体可见动作 |
| `emotion` | 情绪 | 写画面体现出的情绪 |
| `lighting` | 光线 | 写主光、氛围光、背光等 |
| `color_palette` | 色彩 | 写主色关系或关键词 |
| `aesthetic_tags` | 审美标签 | 例：gritty、dreamy、noir |
| `usable_for` | 下游用途 | 例：角色正脸、场景宽镜、光线参考 |
| `selected` | 是否精选 | 建议 `yes/no` |
| `notes` | 备注 | 记录适用和不适用原因 |

最低可用版本至少补齐：

```text
frame_id
timestamp
frame_path
reference_type
usable_for
selected
```

## `shot_list.xlsx`

用途：作为镜头母表，把故事目标、画面目标和生成计划汇总到每一镜。

包含 3 个 sheet：`shots`、`assets_lookup`、`validation_rules`。

### `shots` sheet

| 字段 | 用途 | 填写建议 |
|---|---|---|
| `shot_id` | 镜头 ID，如 `SH_001` | 必须唯一 |
| `sequence_id` | 段落 ID，如 `SEQ_01` | 方便按段组织 |
| `start_ts` | 起始时间 | 有参考视频时填写 |
| `end_ts` | 结束时间 | 有参考视频时填写 |
| `duration` | 时长 | 可以是秒数或时间格式 |
| `priority` | 优先级 | `high/medium/low` |
| `status` | 状态 | `planned/generating/selected/rejected/revise` |
| `story_function` | 故事功能 | 例：建立世界、引入冲突、情绪回落 |
| `beat` | 对应故事节拍 | 例：开场、转折、高潮 |
| `information_reveal` | 信息增量 | 这一镜新告诉观众什么 |
| `emotion` | 核心情绪 | 例：压迫、悬疑、松弛 |
| `tension_level` | 紧张度 1-5 | 用于节奏控制 |
| `characters` | 角色 ID | 只写 ID |
| `scene` | 场景 ID | 只写 ID |
| `subject` | 画面主体 | 写观众主要看什么 |
| `action` | 主体动作 | 写动作目标，不写空话 |
| `composition` | 构图 | 可写画面组织方式 |
| `shot_size` | 景别 | 例：wide、medium、close_up |
| `camera_angle` | 机位 | 例：eye_level、high_angle |
| `camera_motion` | 镜头运动 | 例：push_in、pan_left、static |
| `foreground` | 前景 | 需要时写 |
| `background` | 背景 | 需要时写 |
| `lighting` | 光线 | 这一镜实际需要的光线 |
| `color_palette` | 色彩 | 这一镜主色关系 |
| `mood` | 氛围 | 与 `emotion` 区分时填写 |
| `texture` | 质感 | 例：grainy、glossy、dusty |
| `aesthetic_rule_ref` | 审美规则引用 | 例：`AESTHETIC_MAIN` 或章节名 |
| `style_rule_ref` | 风格规则引用 | 例：`STYLE_MAIN` |
| `reference_frames` | 参考图 ID | 多个 ID 用分号分隔 |
| `asset_refs` | 角色/场景/风格资产 ID | 多个 ID 用分号分隔 |
| `keyframe_ref` | 关键帧路径或 ID | 可空 |
| `consistency_anchor` | 一致性锚点 | 必须具体，不写“保持一致” |
| `image_prompt` | 图像提示词 | 能直接作为草案 |
| `video_prompt` | 视频提示词 | 能直接作为草案 |
| `negative_prompt` | 负向提示词 | 针对漂移问题写具体 |
| `generation_mode` | 生成模式 | `text_to_image/image_to_image/image_to_video/multi_ref_video` |
| `suggested_tool` | 建议工具 | 例：即梦、可灵 |
| `expected_output` | 期望输出 | `image/video` |
| `output_ratio` | 输出比例 | `16:9/9:16/1:1/4:5/other` |
| `select_path` | 最终入选路径 | 产出后补 |
| `gen_log_ref` | 生成日志 ID | 多个 ID 用分号分隔 |
| `notes` | 备注 | 记录局部补充说明 |

第一版必填字段：

```text
shot_id
sequence_id
duration
story_function
emotion
characters
scene
subject
action
reference_frames
asset_refs
consistency_anchor
generation_mode
expected_output
priority
```

### `assets_lookup` sheet

用途：给 `shot_list.xlsx` 提供轻量级资产索引。

| 字段 | 用途 | 填写建议 |
|---|---|---|
| `asset_id` | 资产 ID | 例：`CH_001` `SC_001` `STYLE_MAIN` |
| `asset_type` | `character/scene/style/reference` | 与实际类型一致 |
| `asset_name` | 资产名称 | 面向人阅读 |
| `file_path` | 文件路径 | 指向实际资产文件或参考图 |
| `description` | 简短说明 | 1-2 句即可 |
| `prompt_anchor` | 可复用锚点 | 简洁描述核心识别信息 |
| `status` | 状态 | `active/draft/deprecated` |

### `validation_rules` sheet

用途：记录必填字段与枚举值，供脚本或人工检查。

建议只做两件事：

- 记录必填列
- 记录短枚举值

不要把长篇说明塞进这个 sheet。

## `gen_log.xlsx`

用途：记录每轮生成和每次修正，供筛选和复盘。

### `generations` sheet

| 字段 | 用途 | 填写建议 |
|---|---|---|
| `gen_id` | 生成记录 ID，如 `GEN_001` | 必须唯一 |
| `shot_id` | 对应镜头 ID | 必须能在 `shot_list.xlsx` 找到 |
| `round` | 第几轮生成 | 从 1 开始 |
| `tool` | 工具 | 例：即梦、可灵、Seedance |
| `mode` | 生成模式 | 文生图、图生图、图生视频、多图参考视频 |
| `reference_used` | 使用的参考图 | 只写 `REF_*` |
| `prompt_version` | 提示词版本 | 例：`v1` `v2.1` |
| `prompt_source` | 提示词来源 | 例：直接来自镜头表、基于 review 调整 |
| `output_file` | 输出文件路径 | 指向实际文件 |
| `result_type` | `image/video` | 与输出一致 |
| `selected` | `yes/no` | 是否入选 |
| `issue` | 问题类型 | 建议用标准枚举 |
| `fix_strategy` | 下一轮修正策略 | 必须可执行 |
| `final_note` | 最终备注 | 总结本轮结果 |

常用 `issue`：

```text
face_drift
costume_drift
scene_drift
motion_stiff
emotion_miss
composition_off
lighting_off
style_drift
bad_transition
other
```

## 填表顺序建议

1. 先补 `frame_tags.xlsx` 的精选参考图
2. 再建立 `assets_lookup`
3. 再补 `shots` 必填字段
4. 生成后回写 `gen_log.xlsx`
5. 最后把入选结果回填到 `select_path` 和 `gen_log_ref`

## 常见错误

- 表头被手动改名
- `characters` 列混入自然语言描述
- `consistency_anchor` 写成空话
- `reference_used` 写文件名而不是 `REF_*`
- `gen_log.xlsx` 里的 `shot_id` 无法回到镜头表
