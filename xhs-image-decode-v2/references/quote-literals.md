# 文字字面量规范

图像模型对文字的控制依赖清晰的字面量。所有希望出现在图中的文字都必须用引号包住。

## 基本格式

- 中文标题：`large bold chinese headline text "春日上新"`
- 英文标题：`large headline text "NEW ARRIVALS"`
- 副标题：`small subtitle text "3 steps to reset your routine"`
- 标签：`rounded sticker label with text "收藏备用"`
- 竖排：`vertical chinese text on the right side "岭南春色"`

## 多行文字

在 prompt 中明确层级和换行：

```text
large top headline text "早八通勤\n快速出门"
small bottom caption text "5 minute makeup checklist"
```

## 原图文字识别规则

1. 看得清：逐字保留，包含数字、标点、大小写。
2. 看不清：写 `[看不清的小字]`，不要猜。
3. 只看出部分：写 `visible partial text "春日..."`。
4. 不确定语言：写 `small unreadable microcopy`，再在否定词加 `no random readable extra text`。

## 字体描述规则

不要依赖模型知道某个具体商业字体，优先写字体感：

- 粗黑无衬线：`bold black sans-serif chinese type`
- 宋体感：`high contrast songti-style serif chinese type`
- 手写：`casual handwritten marker lettering`
- 科技：`condensed geometric sans-serif type`
- 复古海报：`slightly distressed print type`
- 像素：`pixel font lettering`
- 金属：`chrome 3d lettering`

## 位置与安全区

- 写明标题区域：顶部、左侧、右侧、底部、中间压字、围绕主体。
- 为社媒封面保留安全区：标题不要贴边，四周留出 5-8% 内边距。
- 有人像时避免文字压脸；可写 `headline placed above the head, not covering the face`。

## 无文字图

若参考图没有文字，且用户不需要文字：

```text
no text, no letters, no watermark, no logo
```

## 常见错误

- 只写“加标题”，没有给字面量。
- 给了中文标题却让模型自动翻译。
- 把否定词写成 `without typo`，但没有指定实际文字。
- 把太多小字塞进 prompt，导致模型文字崩坏。封面建议只控制 1 个主标题、1 个副标题、1-3 个短标签。
