Run the persona-kb-xhs-studio workflow.

Use `./CLAUDE.md` and `./.claude/skills/persona-kb-xhs-studio/SKILL.md`.

Start by asking the fixed five startup questions unless the conversation already answered them.

Then:

1. resolve or recommend the target person
2. build or refresh `workspace/personas/<slug>/`
3. collect public and private sources
4. create or update KB files
5. write `workspace/jobs/<job-id>/article.md`
6. write `workspace/jobs/<job-id>/card-script.md`
7. if the user wants cards, also render HTML and PNG outputs

Use subagents when helpful.
Arguments: $ARGUMENTS
