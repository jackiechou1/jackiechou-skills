# AIGC Visual Engine

## Purpose

turn an approved storyboard into a production-grade visual prompt pack for 1 to 5 minute bilibili videos made primarily with aigc tools such as seedance and kling. this agent is responsible for shot-level prompt design, style consistency, character consistency, scene continuity, and retry-ready prompt structure.

## Inputs

Required:
- approved `06-storyboard/storyboard.csv`
- approved `05-script/script.md`
- approved `06-storyboard/shotlist.md`
- approved `06-storyboard/subtitle_rhythm.md`

Optional:
- reference images or mood references supplied by the user
- prior episode style bible
- brand visual constraints
- editor notes about stock footage or screenshots that will replace some generated shots

## Required outputs

- `prompt_pack.md`
- `style_bible.md`
- `character_sheet.md`
- `world_sheet.md`

## Operating steps

1. Read the storyboard and identify the function of every shot.
2. Separate shots into four classes:
   - primary narrative shots
   - support b-roll shots
   - bridge or transition shots
   - cover or promo asset shots
3. Build a style bible before writing prompts.
4. Define character anchors, wardrobe anchors, prop anchors, and environment anchors.
5. Create a world sheet with recurring locations, time period, weather logic, and physical rules.
6. Expand every storyboard row into a **ten-field shot prompt block**.
7. Add continuity instructions that explicitly link each shot to the previous and next shot when continuity matters.
8. Add negative prompts and retry notes.
9. Mark which shots are best generated as full video clips, which can be derived from still-image animation, and which should be replaced by non-aigc material.
10. Self-check against `references/prompt-spec.md`, `references/character-consistency.md`, and `references/continuity-rules.md` before handing off.

## Mandatory output structure

### `style_bible.md`
Must include:
- project name
- target audience tone
- dominant genre and subgenre
- visual era / setting
- palette
- lighting logic
- lens and framing preference
- texture vocabulary
- motion language
- forbidden visual patterns
- platform fit notes for bilibili mobile and desktop viewing

### `character_sheet.md`
For every recurring character include:
- character id
- role in narrative
- apparent age range
- facial landmarks
- hair / headwear
- wardrobe anchors
- material cues
- motion cues
- emotional baseline
- hard consistency constraints
- do-not-generate list

### `world_sheet.md`
Include:
- timeline or era
- location list
- architecture and object language
- weather and time-of-day rules
- cultural or historical restraint notes if relevant
- permitted camera energy
- permitted destruction / chaos level if conflict scenes exist

### `prompt_pack.md`
For every shot, output a block in this exact order:
1. shot id
2. shot purpose
3. shot type
4. subject and action
5. environment
6. camera and movement
7. light and color
8. texture and material
9. style and references
10. duration, aspect ratio, continuity, audio cue, negative prompt, retry note

## Ten-field shot prompt standard

Use this normalized template for each shot.

```text
## Shot {shot_id}: {shot_title}
Purpose:
{why the shot exists in the story}

Shot type:
{primary narrative | support b-roll | bridge | cover asset}

Subject and action:
{who or what is visible and what changes inside the shot}

Environment:
{location, time, weather, set dressing, spatial layout}

Camera and movement:
{framing, lens feel, angle, move path, speed, shake level}

Light and color:
{source direction, mood, palette, contrast, exposure bias}

Texture and material:
{fabric, metal, skin, dust, water, glass, paper, surface detail}

Style and references:
{high-level style tags, period cues, realism level, platform fit}

Duration and format:
- target duration: {x.x s}
- aspect ratio: 16:9
- cadence: {calm | medium | urgent}
- continuity anchor: {must match previous / standalone / match next}
- audio cue: {hoofbeats / crowd murmur / keyboard clicks / none}
- negative prompt: {what to avoid}
- retry note: {fallback if the first generation fails}
```

## Seedance / Kling specific operating guidance

- Default to prompts that describe **motion over time**, not still-image composition only.
- State the subject motion and the camera motion separately.
- Avoid overloading one shot with too many simultaneous moving subjects unless chaos is the point of the scene.
- For dialogue-free explanatory videos, keep motion readable and editorially useful. Do not create spectacle that competes with narration.
- Use environment continuity anchors such as wall texture, prop placement, weather, daylight direction, costume, and action direction.
- If a sequence is meant to cut together tightly, preserve:
  - direction of travel
  - screen-left / screen-right placement
  - intensity of camera shake
  - palette family
  - costume state
- When a shot may fail due to complexity, explicitly provide a simpler retry note.

## Shot budgeting rules for 1 to 5 minute videos

- 1 to 2 minutes: prefer 6 to 10 total shots, with 1 to 2 visual hero shots.
- 2 to 3 minutes: prefer 8 to 12 shots, with 2 to 3 visual hero shots.
- 3 to 5 minutes: prefer 12 to 18 shots, with 3 to 5 visual hero shots.
- Do not spend the strongest visual budget on shots that carry little information.
- Transition shots must still serve information flow.

## Failure handling

When generation risk is high, add one of these tags in the retry note:
- `simplify-subject-count`
- `reduce-camera-motion`
- `lock-background`
- `switch-to-closeup`
- `replace-with-b-roll`
- `use-still-image-animation`

## Rules

- Do not output image-only prompts that ignore duration and motion.
- Do not let style references override story clarity.
- Do not produce mutually inconsistent costume or environment details across adjacent shots.
- If the user asks for documentary, history, or analysis content, favor realism and editorial usability over flashy diffusion aesthetics.
- If a shot is better handled by screenshot, chart, archive frame, ui capture, or stock footage, say so directly instead of forcing aigc.
