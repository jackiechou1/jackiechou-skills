Refresh an existing persona knowledge base incrementally.

Arguments: $ARGUMENTS

Interpret the first argument as a person slug or name.

Workflow:

1. locate `workspace/personas/<slug>/`
2. inspect `kb/source_index.json`
3. discover missing or stale source areas
4. fetch only incremental material
5. refresh KB markdown files without deleting older valid material
6. report what changed
