# 质量检查清单

这份清单用于检查每一层内容是否达到“可继续往下游流转”的标准。

## 总体检查

- 文件是否落在正确层级
- 是否用统一 ID 串联实体
- 是否把“已确认”和“待补充”分开
- 是否存在空话字段，例如“保持一致”“风格统一”
- 是否能追溯到上游视频、截图、参考图或资产

## 00_brief 检查

- 故事主线是否清楚
- 每一段是否明确写了“发生什么”
- 角色之间的关系和功能是否明确
- 情绪变化是否沿段落推进，而不是散点记录
- 哪些内容适合复用、哪些内容适合改编是否分清
- 世界观、场景基调、光线和色彩是否已写到能供下游使用
- 是否避免提前进入截图级视觉拆解

达到最低标准时，应能回答：

```text
这个故事讲什么
谁在推动情节
哪些内容必须保留
哪些地方可以改编
```

## 01_reference_analysis 检查

- 参考图是否按 `character / scene / composition / lighting / color / motion` 分类
- 每张精选参考图是否知道下游用途
- `frame_tags.xlsx` 是否至少记录 `frame_id` `timestamp` `frame_path` `reference_type`
- `image_content_breakdown.md` 是否按人物、场景、构图、光线、色彩、动作拆开分析
- `aesthetic_rules.md` 是否总结了必须保留和禁止偏离的视觉特征
- 是否区分“原始抽帧”和“精选参考图”
- 是否避免把全部截图都升级成资产

达到最低标准时，应能回答：

```text
哪些图可做角色锚点
哪些图可做场景锚点
哪些图只适合做光线或构图参考
```

## 02_asset_bible 检查

- 每个角色是否有 `CH_###`
- 每个场景是否有 `SC_###`
- 每个角色/场景是否有 `consistency anchor`
- 是否有 `positive prompt block` 和 `negative prompt block`
- `locked elements` 与 `changeable elements` 是否分清
- 资产引用的参考图是否来自 `key_reference_selects/` 或 `frame_tags.xlsx`
- `style_rules.md` 是否提炼出全局风格共性
- 是否避免把镜头级临时指令塞进资产文件

达到最低标准时，应能回答：

```text
这个角色最不能漂移什么
这个场景最不能漂移什么
全片风格最不能偏离什么
```

## 03_storyboard 检查

- `shot_id` 是否唯一
- 每个镜头是否有 `story_function` 和 `emotion`
- 每个镜头是否引用角色、场景、参考图和资产
- `consistency_anchor` 是否具体，而不是只写“保持一致”
- `image_prompt` / `video_prompt` 是否能直接作为生成草案
- `generation_mode` 和 `expected_output` 是否明确
- 同一段内镜头节奏是否合理
- 关键镜头是否覆盖故事高点和情绪转折

达到最低标准时，应能回答：

```text
这镜讲什么
这镜看什么
这镜靠什么生成
这镜靠什么保持一致
```

## 04_manual_generation 检查

- `gen_log.xlsx` 中每条记录是否有有效 `shot_id`
- 每轮生成是否记录工具、模式、参考图和提示词版本
- 输出文件路径是否写清楚
- `selected` 是否明确
- `issue` 是否能归类
- `fix_strategy` 是否可执行
- `review_notes.md` 是否总结了工具表现和下一轮动作
- 入选结果是否能回写到 `shot_list.xlsx`

达到最低标准时，应能回答：

```text
这一轮为什么失败
下一轮具体改什么
哪个工具对哪类镜头更稳
```

## 红灯信号

- 没有 ID
- 表格字段被改名
- 内容全是大段散文，没有结构化字段
- 明明没有证据，却把内容写成已确认
- 参考图和下游资产断链
- 复盘只写“效果不好”，不写具体修正动作
