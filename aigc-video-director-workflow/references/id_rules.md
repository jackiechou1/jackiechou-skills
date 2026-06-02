# ID 命名与引用规则

统一 ID 是这套项目能闭环的关键。所有文件、表格、参考图和生成日志都应使用稳定 ID，并通过 ID 串联上下游。

## 核心原则

- 先分配 ID，再写内容
- 一个实体只保留一个主 ID
- 下游只引用上游 ID，不复制大段描述
- 同一类型 ID 不重号
- 不为了“好看”临时改 ID，除非同步修复全部引用

## ID 类型

| 类型 | 格式 | 示例 | 用途 |
|---|---|---|---|
| 角色 | `CH_###` | `CH_001` | 角色资产、镜头表、参考图关联 |
| 场景 | `SC_###` | `SC_001` | 场景资产、镜头表、参考图关联 |
| 参考图 | `REF_*` | `REF_CH_001` | 精选参考图、帧标签、镜头引用 |
| 风格 | `STYLE_*` | `STYLE_MAIN` | 全片或局部风格规则 |
| 镜头 | `SH_###` | `SH_001` | 镜头母表、生成日志、输出结果 |
| 生成记录 | `GEN_###` | `GEN_001` | 人工生成日志 |

## 命名建议

### 角色文件

```text
02_asset_bible/characters/CH_001_protagonist.md
02_asset_bible/characters/CH_002_guard.md
```

### 场景文件

```text
02_asset_bible/scenes/SC_001_neon_alley.md
02_asset_bible/scenes/SC_002_train_platform.md
```

### 精选参考图

使用“参考类型 + 序号 + 内容描述”的命名：

```text
REF_CH_001_face_front.png
REF_CH_002_full_body.png
REF_SC_001_neon_alley_wide.png
REF_COMP_001_center_closeup.png
REF_LIGHT_001_blue_magenta_backlight.png
REF_COLOR_001_desaturated_blue.png
REF_MOTION_001_running_sideview.png
```

### 生成结果

按镜头分文件夹，文件名标明类型、版本和工具：

```text
04_manual_generation/outputs/SH_001/img_v1_jimeng.png
04_manual_generation/outputs/SH_001/img_v2_jimeng.png
04_manual_generation/outputs/SH_001/video_v1_kling.mp4
04_manual_generation/selects/SH_001_final.mp4
```

## 表格中的引用写法

### `shot_list.xlsx`

```text
characters = CH_001; CH_002
scene = SC_001
reference_frames = REF_CH_001; REF_SC_001; REF_LIGHT_001
asset_refs = CH_001; SC_001; STYLE_MAIN
gen_log_ref = GEN_001; GEN_002
```

规则：

- 多个 ID 用分号分隔
- 不混入自然语言描述
- 同一单元格内保持同一类信息

### `frame_tags.xlsx`

```text
frame_id = REF_CH_001
characters = CH_001
scene = SC_001
```

### `gen_log.xlsx`

```text
gen_id = GEN_001
shot_id = SH_001
reference_used = REF_CH_001; REF_SC_001
```

## 什么时候新建 ID

- 新出现且会反复复用的角色：新建 `CH_###`
- 新出现且会反复复用的空间：新建 `SC_###`
- 被下游反复引用的精选参考图：新建 `REF_*`
- 可跨镜头复用的全局风格：新建 `STYLE_*`
- 每个镜头：新建 `SH_###`
- 每次生成记录：新建 `GEN_###`

## 什么时候不要新建 ID

- 只出现一次、且不会复用的临时描述
- 只是同一个角色的不同表情，不需要单独变成新角色
- 只是同一个场景的不同角度，不需要单独变成新场景
- 没进入下游的普通抽帧，不一定都要升级为精选 `REF_*`

## 必须检查

- `shot_id` 必须唯一
- `gen_log.xlsx` 的 `shot_id` 必须能在 `shot_list.xlsx` 中找到
- `characters`、`scene`、`asset_refs` 中出现的 ID 应能在 `assets_lookup` 或对应资产文件中找到
- `reference_frames` 应来自 `key_reference_selects/` 或 `frame_tags.xlsx`
- 删除或重命名 ID 时，必须同步修复全部引用

## 常见错误

- 在 `shot_list.xlsx` 里直接写“女主、男主、夜巷”而不是 `CH_001; CH_002; SC_001`
- 参考图文件名和 `frame_id` 不一致
- 同一个角色在不同文件里出现多个 ID
- 重排 ID 后没有更新 `gen_log.xlsx`
- 把 `STYLE_MAIN` 写进角色文件名或场景文件名
