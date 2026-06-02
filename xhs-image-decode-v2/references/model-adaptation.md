# 跨模型适配

不同图像模型对长 prompt、文字、否定词和结构化输入的敏感度不同。这里给出保守适配方式，避免依赖某个模型的私有语法。

## 通用版

适合大多数图像模型。使用完整自然语言，保留 7 维度顺序，否定词在末尾。

结构：

```text
[format and composition]. [style anchor]. [subject and state]. [lighting and material]. [literal text]. [mood anchors]. no ...
```

## gpt image 2 方向

- 使用自然语言完整句。
- 引号字面量写清楚，例如 `headline text "..."`。
- 文字层级和位置要明确。
- 对“不要出现额外文字”写在末尾：`no extra text, no watermark`。

## nano banana 2 方向

- 保留参考图骨架时，先写 `keep the same composition, lighting, and typography hierarchy`。
- 主体替换写成独立句，避免模型改动整体版式。
- prompt 不要过度堆砌同义词；保留清晰变量。

## seedream 方向

- 对中文标题和中文氛围锚点保持中文。
- 版式、主体、文字分句明确。
- 对摄影图使用英文摄影锚点，对文化氛围使用中文名词锚点。

## mai-image 方向

- 保持简洁、强结构。
- 多版本输出时，每个版本都复用同一骨架，只替换变量。
- 对产品图强调材质、阴影、背景和反射。

## 极简短 prompt 版

当模型或界面不适合长 prompt 时，压缩成 6 句：

```text
[画幅与构图].
[风格锚].
[主体状态].
[光影材质].
[文字字面量].
[氛围锚点].
no ...
```

## 参数化版

适合用户要继续批量生成：

```text
主题：[subject]
标题：[title]
画幅：[ratio]
风格锚：[style anchor]
构图：[composition]
光影：[lighting]
氛围：[mood anchors]
否定词：[negative prompts]
```
