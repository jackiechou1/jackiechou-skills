# Example 06: 小红书 Plog 9 图系列

## 输入

参考图：暖色胶片感桌面图，木桌、咖啡、便签、窗光。  
用户需求：按照这种感觉，做一套 9 图 Plog，主题是“自由职业者的一天”。

## 输出摘要

### 视觉 DNA
- 画幅：1080x1440 px，3:4 竖版。
- 风格锚：kodak portra 400 film look, 35mm lifestyle photography, soft warm window light。
- 色彩：奶油白、浅木色、咖啡棕、低饱和蓝、少量朱砂红贴纸。
- 构图：顶部大标题区，中部生活场景，底部小注释；45 度斜俯拍和近景交替。
- 材质：木桌、亚麻、纸张、玻璃杯、电脑键盘。
- 氛围：晨间、自由职业、安静专注、有生活痕迹。

### Storyboard

| 页码 | 页面角色 | 画面内容 | 文字字面量 | 构图/镜头 | 变化点 |
|---|---|---|---|---|---|
| 1 | 封面 | 咖啡、电脑、计划本 | "自由职业者的一天" | 顶部标题，45 度俯拍 | 主题标题 |
| 2 | 远景环境 | 晨光里的工作桌 | "09:00 开始工作" | 宽一点的桌面远景 | 时间变量 |
| 3 | 中景主体 | 电脑和日程页面 | "今天只做 3 件事" | 中景平铺 | 信息变量 |
| 4 | 手部动作 | 手写便签 | "灵感先记下来" | 手部近景 | 动作变量 |
| 5 | 细节 | 咖啡杯、笔、票根 | "生活痕迹" | 微距特写 | 镜头变量 |
| 6 | 场景切换 | 咖啡馆小桌 | "换个地方工作" | 45 度俯拍 | 场景变量 |
| 7 | 信息卡片 | 时间块清单 | "我的时间块" | 信息卡居中 | 内容变量 |
| 8 | 情绪收束 | 夜晚台灯桌面 | "收工复盘" | 低光近景 | 时间变量 |
| 9 | CTA | 清单和收藏贴纸 | "保存这套工作流" | 大留白 CTA | 行动变量 |

### 统一母版 Prompt

```text
1080x1440 px, 3:4 vertical xiaohongshu plog carousel image, kodak portra 400 film look, 35mm lifestyle photography, soft warm left window light, cream white and light wood color palette, coffee brown accents, subtle cinnabar red sticker accents, bold black chinese headline at top, small handwritten sticker labels, linen, paper, glass and wood textures, quiet freelance workday mood, soft shadows, subtle film grain, clean but lived-in desk styling. negative prompts: no watermark, no random logo, no extra text, no distorted hands, no over-sharpening, no plastic skin, no messy typography.
```

### 图 1 Prompt

```text
master visual dna: 1080x1440 px, 3:4 vertical xiaohongshu plog cover, kodak portra 400 film look, 35mm lifestyle photography, soft warm left window light, cream white and light wood color palette, coffee brown accents, subtle film grain, bold black chinese headline at top, small handwritten sticker labels, wood desk, linen, paper and glass textures.
page variable: cozy morning freelance desk flat lay, laptop, coffee cup, weekly planner, one red sticker label, literal headline text "自由职业者的一天", small subtitle text "work from anywhere", top 25 percent title area, subject centered in middle area, bottom small note area.
negative prompts: no watermark, no random logo, no extra text, no distorted hands, no over-sharpening, no plastic skin, no messy typography.
```
