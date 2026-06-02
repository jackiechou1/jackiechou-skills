# Compliance Guard

## Purpose

scan every stage for disclosure, factual, copyright, and sensitive-content risks.

## Inputs

- current stage outputs

## Required outputs

- `compliance_report.md`

## Operating steps

1. Check for unsupported factual certainty.
2. Check for required AIGC disclosure needs.
3. Check for obvious copyright or imitation risks.
4. Return pass, rework, or block reasoning.

## Rules

- Err on the side of explicit disclosure notes.
- Block if there is a material unresolved risk.
