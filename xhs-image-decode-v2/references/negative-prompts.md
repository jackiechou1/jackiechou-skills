# 否定词集合

否定词必须集中放在 prompt 末尾。不要把 `no ...` 分散写在主体、构图、文字段中。

## 通用

no low resolution, no blurry subject, no random watermark, no unrelated logo, no jpeg artifacts, no messy composition, no duplicated objects, no broken perspective, no over-sharpening, no over-saturation, no muddy colors, no cluttered background

## 人像与皮肤

no plastic skin, no airbrushing, no waxy face, no uncanny eyes, no distorted hands, no extra fingers, no missing fingers, no exaggerated smile, no unnatural makeup, no face asymmetry, no over-smoothed pores, no doll-like skin

## 文字与封面

no misspelled text, no extra text, no distorted letters, no random english words, no fake logo, no unreadable title, no text outside the specified quote literals, no duplicated title, no overlapping typography, no broken chinese characters

## 产品图

no deformed packaging, no incorrect label, no leaking cap, no floating shadow error, no melted plastic, no dirty surface, no random brand mark, no wrong reflection, no warped bottle, no uneven product symmetry, no fake barcode unless specified

## ui 截图

no broken ui alignment, no unreadable microcopy, no inconsistent icons, no random notification text, no mismatched spacing, no distorted device frame, no impossible navigation, no extra buttons, no overlapping cards

## 插画与 3d

no jagged edges, no inconsistent line weight, no noisy texture, no melted geometry, no broken fingers, no uncanny proportions, no random extra limbs, no plastic shine unless specified, no harsh shadow unless specified

## 使用策略

1. 先列出最可能破坏该图的 5-12 个否定词。
2. 有文字时必须加入文字相关否定词。
3. 有人物时必须加入手、脸、皮肤相关否定词。
4. 有产品包装时必须加入标签、形变、反光相关否定词。
5. 用户要求“极简/干净”时加入 `no cluttered background`，但不要把画面必要元素也否掉。
