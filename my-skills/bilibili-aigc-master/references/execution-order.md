# Execution Order

Use this workflow in order. Do not skip.

1. `01-project-intake`
2. `02-channel-strategy`
3. `03-topic-research`
4. `04-evidence-builder`
5. `05-script-writer`
6. `06-storyboard-director`
7. `07-aigc-visual-engine`
8. `08-aigc-voice-engine`
9. `09-asset-qc`
10. `10-edit-packager`
11. `11-title-cover`
12. `12-release-ops`
13. `13-review-analyst`

After every stage, run:
- `90-compliance-guard`
- `91-quality-gate`

## Read permissions by stage
- A stage may read all prior approved stage outputs.
- A stage may not depend on future stage files.
- A stage may read shared schemas and templates.

## Special rules
- `04-evidence-builder` is mandatory for factual content.
- `07-aigc-visual-engine` must translate storyboard rows into shot-level prompt outputs.
- `09-asset-qc` must happen before edit packaging.
- `13-review-analyst` only runs when the user provides or confirms performance metrics.
