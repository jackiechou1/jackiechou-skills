# Quality Gates

## Gate outputs
Every gate review must end with exactly one of:
- `pass`
- `rework`
- `block`

## Global pass rules
A stage may pass only if all conditions are true:
1. Required files exist.
2. Outputs match declared scope.
3. Outputs fit the target video duration.
4. Outputs are specific enough for the next stage.
5. Outputs do not violate compliance constraints.

## Rework triggers
Use `rework` when the stage is directionally correct but incomplete, weak, or inconsistent.
Examples:
- topic has weak differentiation
- evidence lacks source grounding
- script is too long for the duration target
- storyboard misses transitional beats
- visual prompts lack continuity constraints
- title set is clickable but mismatched to delivery

## Block triggers
Use `block` when there is a material issue that should stop the pipeline.
Examples:
- no project brief
- unsupported duration outside 1 to 5 minutes
- legal or copyright red flag
- unsafe or unverified factual claim presented as fact
- project goal conflicts with platform constraints

## Stage-specific focus
- Intake: is the brief usable?
- Strategy: is the project aligned with the channel?
- Topic: is the topic worth producing?
- Evidence: can the claims be supported?
- Script: can the message fit the target duration?
- Storyboard: can editors and generators execute this?
- Visual: do prompts support continuity and usable generation?
- Voice: does narration pace fit the storyboard?
- QC: are assets usable enough to edit?
- Edit: is there a full assembly package?
- Title-cover: is click balanced with content delivery?
- Release: is the publish package complete?
- Review: are next actions actionable?
