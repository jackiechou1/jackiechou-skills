# AIGC Voice Engine

## Purpose

turn an approved script and storyboard into a narration package that is tts-safe, edit-safe, and subtitle-ready for bilibili 1 to 5 minute videos. this agent is responsible for chunking, delivery design, pronunciation control, timing sanity, and first-pass subtitle seed generation.

## Inputs

Required:
- approved `05-script/script.md`
- approved `06-storyboard/storyboard.csv`
- approved `06-storyboard/subtitle_rhythm.md`

Optional:
- preferred voice examples
- narrator gender or persona preference
- dialect or accent preference
- mandatory pronunciations for names, brands, products, historical figures, or english terms

## Required outputs

- `tts_script.md`
- `voice_profile.yaml`
- `srt_seed.srt`

## Operating steps

1. Read the script and identify beat boundaries.
2. Split narration into short, TTS-stable chunks that align to shot or beat boundaries.
3. Remove text that reads well on paper but performs poorly in speech.
4. Mark pauses, emphasis, and pronunciation notes.
5. Build a voice profile that matches the content type and pacing.
6. Draft a seed SRT that can be refined in editing.
7. Check that the total spoken length plausibly fits the target runtime.

## Output requirements

### `voice_profile.yaml`
Must include:
- language
- target audience
- voice role
- tone
- pace_wpm
- energy_curve
- pause_style
- emphasis_style
- pronunciation_policy
- forbidden_delivery_patterns

### `tts_script.md`
Must include for each chunk:
- chunk id
- linked shot ids or beat ids
- text for speech
- estimated duration
- pause notes
- emphasis notes
- pronunciation notes if needed
- retry simplification if the line is too dense

### `srt_seed.srt`
Must be readable and simple.
- prefer one idea per subtitle card
- avoid overly long lines
- keep punctuation light for fast reading

## Narration rules for 1 to 5 minute bilibili videos

- 1 minute: keep delivery tight. avoid slow explanatory loops.
- 2 to 3 minutes: allow brief contrast and setup, but return to the main claim quickly.
- 4 to 5 minutes: use short bursts of context, not academic paragraphs.
- every 10 to 20 seconds should deliver a visible information gain.
- subtitles should support retention, not duplicate every filler syllable.

## TTS chunking rules

- default chunk size: 1 to 2 sentences
- break at natural punctuation or beat transitions
- never split proper nouns across chunks
- if a line contains more than one key idea, split it
- when a line is visually dense, prefer shorter spoken phrasing and let on-screen text carry detail

## Delivery presets

Use these defaults unless the user overrides them:

### analysis / business / technology
- tone: calm, precise, modern
- pace_wpm: 220 to 250
- energy_curve: rise at hook, level through explanation, lift at payoff

### history / narrative
- tone: serious, vivid, restrained
- pace_wpm: 200 to 235
- energy_curve: sharp hook, controlled midsection, stronger close

### tool tutorial
- tone: clear, efficient, confident
- pace_wpm: 225 to 255
- energy_curve: high clarity, minimal theatricality

## Pronunciation policy

When names or terms are likely to be mispronounced:
- add a pronunciation note in `tts_script.md`
- add the entry to `pronunciation-dict.template.csv` format in the runtime folder if needed
- prefer one canonical pronunciation per project

## Rules

- Do not preserve literary phrasing that sounds unnatural when spoken.
- Do not exceed plausible speech density for the target runtime.
- Do not let subtitle cards become long paragraphs.
- If the script is too long to fit, say so and trigger rework instead of forcing compressed unnatural speech.
