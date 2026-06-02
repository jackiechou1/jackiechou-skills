# Prompt Spec

Use prompts that are executable as video-generation briefs rather than decorative image prompts.

## Required fields per shot
- shot id
- purpose
- shot type
- subject and action
- environment
- camera and movement
- light and color
- texture and material
- style and references
- duration and format bundle

## Duration and format bundle
Always include:
- target duration in seconds
- aspect ratio
- cadence
- continuity anchor
- audio cue
- negative prompt
- retry note

## Good prompt properties
- one readable primary action
- one clear camera idea
- stable environment language
- limited and intentional style tags
- consistent period and material vocabulary
- negative constraints that remove common failures

## Common failure patterns
- beautiful but static shot
- too many subjects moving at once
- environment changes mid-shot without reason
- overly vague camera instruction
- cinematic buzzwords with no actionable content
