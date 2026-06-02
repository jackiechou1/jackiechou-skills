# Workflow

## Full pipeline

### Step 1: normalize the project brief
Create `project_brief.json` with:
- premise and logline
- format and target duration
- audience, genre, theme, and tone
- visual style intent
- provider preferences
- constraints and review checkpoints

### Step 2: build the screenplay package
Use the screenwriting rules in `screenwriting-guidelines.md`.
Produce:
- `story_bible.json`
- `character_bible.json`
- `screenplay.md`
- `memory_checkpoint.json`
- `scene_list.json`

### Step 3: create the shot list
Convert scenes into shots. Every shot must include:
- stable ids
- shot goal
- subject and environment
- action and emotion
- camera language
- lighting and mood
- duration
- continuity references

### Step 4: compile storyboard image tasks
For every shot:
- build an image prompt from the shot seed, style bible, and continuity references
- decide provider order
- store a negative prompt
- point back to the owning shot id
- define the expected output path

### Step 5: compile video tasks
For every shot:
- choose `i2v` if a storyboard image exists
- otherwise choose `t2v`
- compile camera movement, timing, lighting, and action instructions
- include reference image ids or continuity references when available

### Step 6: assemble the run manifest
Combine all tasks into one manifest with:
- project metadata
- provider defaults
- task ordering
- counts and output directories

### Step 7: review and rerun
After each compile stage:
- pause at approval gates unless auto-approved
- approve the stage or reject it with a rerun scope
- preserve ids and references during reruns

## Minimal valid entrypoints

- **brief only** -> run the full pipeline
- **script only** -> start at step 3
- **shot list only** -> start at step 4
- **task package only** -> validate and execute

## Execution, review, and editorial handoff

After video task compilation, treat execution as a separate runtime. Once outputs exist, run a review pass before building any editorial timeline manifest. This keeps qa and reruns independent from planning.
