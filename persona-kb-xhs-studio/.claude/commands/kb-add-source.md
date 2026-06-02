Add one or more user-provided sources to an existing persona knowledge base.

Arguments: $ARGUMENTS

Interpret:

- first token or phrase = target person or slug
- remaining tokens = URL, file path, or source references

Then:

1. locate or create the persona KB directory
2. save the source into raw storage
3. normalize the content
4. update `kb/source_index.json`
5. refresh beliefs, frameworks, quotes, and topics if the new source materially changes them
