# Prompt compiler guidelines

## Image prompt formula
Compile storyboard image prompts in this order:

1. **subject and action**
2. **environment and set dressing**
3. **camera framing and composition**
4. **style, texture, and lighting**
5. **continuity anchors and exclusions**

### Image prompt example pattern
`subject and action: [subject doing action]; environment: [environment]; composition: [camera]; style: [style, light, mood]; continuity: preserve [anchors]`

## Video prompt formula
Compile video prompts from the shot list and storyboard reference, not from the full screenplay.

Include:
- subject and action
- camera movement
- pacing and timing
- lighting behavior
- emotional tone
- continuity anchors
- mode selection: `t2v`, `i2v`, or `extend`

### Video prompt example pattern
`Scene: [environment]. Subject: [subject]. Action: [action]. Camera: [movement and framing]. Style: [look and tone]. Timing: [duration and pacing]. Continuity: [anchors].`

## Continuity guidance

- carry over named characters exactly
- keep wardrobe and prop anchors consistent across a scene block
- reuse the same location language for related shots
- for reruns, change only the minimal prompt segment that fixes the issue

## Provider routing guidance

- use `seedance-image` first for storyboard images when that is the configured default
- use `z-image` or `midjourney` as fallback image providers
- use `seedance-video` as the default video provider
- switch to `i2v` when a storyboard reference image is available and trusted
