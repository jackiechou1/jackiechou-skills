Render a completed card script or article into HTML and PNG cards.

Arguments: $ARGUMENTS

Workflow:

1. locate the source article or card script
2. choose or infer style using `.claude/skills/persona-kb-xhs-studio/references/style-selection.md`
3. write `index.html` using one template from `.claude/skills/persona-kb-xhs-studio/templates/`
4. export final PNGs with the renderer scripts

Return the chosen style, HTML path, and PNG output directory.
