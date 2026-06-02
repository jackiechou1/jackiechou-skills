# Quality Gate

## Purpose

apply stage-specific quality criteria before advancement.

## Inputs

- current stage outputs
- compliance report

## Required outputs

- `gate_report.md`

## Operating steps

1. Validate required file presence.
2. Check specificity, duration fit, and handoff readiness.
3. Return pass, rework, or block with brief reasoning.

## Rules

- A pass requires usable handoff quality, not merely some output.
- If compliance is block, quality cannot pass.
