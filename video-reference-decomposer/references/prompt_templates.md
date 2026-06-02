# Prompt templates

Use these as flexible patterns. Do not paste them blindly; adapt to the video's content type, theme, duration, platform, and user goal.

## Universal single-shot prompt

```text
Reference @image [n]. Generate a [suggested duration] shot that preserves the source video's real visual style. Keep the same subject, setting, lighting, camera distance, and motion logic. Show [specific action/information change]. Maintain continuity with the previous shot and prepare for [next beat]. Avoid unrelated cinematic/ad styling unless the source video uses it.
```

## Chinese universal single-shot prompt

```text
参考@图片[n]，生成一个约[建议时长]的单镜头，保留原视频的真实画面质感、主体、场景、光线、镜头距离和运动方式。画面中呈现[具体动作/信息变化]，承接上一镜并自然过渡到[下一段作用]。不要套用无关的电影大片感或广告片质感，除非原视频本身就是这种风格。
```

## Vlog / daily life

```text
Handheld real-life vlog feeling, slightly imperfect framing, natural ambient sound, real location continuity, casual subtitle style, subject behaves naturally instead of posing for an advertisement.
```

```text
真实生活 vlog 质感，手持或小型运动相机跟拍，构图允许轻微不完美，保留环境声和生活噪点，字幕自然，不要摆拍广告感。
```

## Tutorial / screen recording

```text
Clear tutorial shot, readable interface, stable screen framing, visible cursor/tap movement, concise step caption, preserve exact UI state and sequence, no fictional buttons or layout changes.
```

```text
清晰教程镜头，界面文字可读，屏幕构图稳定，光标/手指点击路径明确，步骤字幕简洁，保留原始 UI 状态和操作顺序，不要凭空改变按钮或界面布局。
```

## Product / commercial reference

```text
Product-centered shot, controlled lighting, precise feature reveal, material texture visible, camera movement supports the product benefit, polished but not exaggerated, maintain brand-neutral premium quality.
```

```text
产品主导镜头，光线干净可控，按功能利益点完成揭示，材质纹理清楚，镜头运动服务于卖点表达，质感高级但不过度夸张。
```

## Documentary / interview

```text
Authentic documentary framing, natural pauses, location sound, truthful subtitle rhythm, cutaway evidence if needed, human reaction preserved, no artificial dramatization.
```

```text
真实纪录片式构图，自然停顿和环境声保留，字幕节奏贴近原声，可穿插证据性空镜或反应镜头，不要人为戏剧化。
```

## Full multi-image submission prompt

```text
Use the uploaded images in the exact listed order. Each image represents one functional beat of the source video. Generate a continuous short video that preserves the same subject identity, setting continuity, camera language, lighting progression, subtitle rhythm, and emotional/informational arc. Compress repeated moments, but keep the opening context, key transformation/action, proof point, payoff, and ending memory point.
```

```text
按上传图片顺序生成连续短视频。每张图代表原视频的一个功能段落。保持主体身份、场景承接、镜头语言、光线变化、字幕节奏和情绪/信息弧线一致。可以压缩重复动作，但必须保留开场语境、关键动作/转变、证明点、结果回报和结尾记忆点。
```
