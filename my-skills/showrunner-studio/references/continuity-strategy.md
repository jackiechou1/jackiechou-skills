# Continuity strategy

Use `continuity_pack.json` as the bridge between writing and generation.

## Why it exists

Raw screenplay text is too unstable to serve as the only source of truth for image and video generation. A separate continuity artifact makes reruns predictable.

## Minimum sections

- `style_anchor`: aspect ratio, palette, lighting, camera, reference style, signature elements
- `character_anchors`: stable appearance, wardrobe, recurring props, continuity cues
- `location_anchors`: stable scene geography and time-of-day defaults
- `scene_reference_plan`: which references each scene must carry downstream

## Rerun boundaries

- rewrite the screenplay only when story logic changes
- rebuild continuity when wardrobe, props, visual tone, or location identity changes
- rebuild shot list when coverage strategy changes
- rebuild image tasks when prompt wording, provider routing, or reference bundles change
- rebuild video tasks when motion direction, timing, or image dependencies change

## Practical rule

When a user reports style drift, off-model faces, wardrobe inconsistency, or prop mismatch, inspect the continuity pack first before rewriting prompts or scenes.
