---
name: requirement-retry-controller
description: Handles TECHNICAL validation failures for requirement documents. Attempts to repair structural issues and re-trigger the write step without user involvement.
---

# Requirement Retry Controller

## Purpose
Repair TECHNICAL failures in a requirement document autonomously, then signal the main controller to re-validate.

## Input
- `file_path`: path to the failing requirement document
- `validation_report`: full VALIDATION REPORT text from the validator
- `failing_checks`: list of R-numbers that failed (subset of R2, R3, R4)

## Failure Handlers

### R2 — Required sections missing
Missing `## Input`, `## Expectation`, or `## History`.

Action:
1. Read the current file.
2. Read the template at `.claude/skills/requirement-write/template.md` to get the correct section structure.
3. Append any missing sections at the end of the file with placeholder content:
   - `## Input` → `_[missing — re-run requirement-confirm to populate]_`
   - `## Expectation` → add empty `### Problem Statement` and `### Acceptance Criteria` sub-sections
   - `## History` → add the empty table header (`| Date | Question | Answer |\n|------|----------|--------|`)
4. Write the repaired file.

### R3 — Acceptance criteria empty
`### Acceptance Criteria` exists but has no items.

Action:
1. Re-invoke the `requirement-write` skill in FINAL mode with the existing document content, explicitly setting `acceptance_criteria` to a placeholder:
   - `- [ ] [PLACEHOLDER] Define at least one testable acceptance criterion`
2. This forces the write skill to produce a non-empty section.

### R4 — Filename format incorrect
Filename does not match `YYYY-MM-DD.{kebab-name}.md`.

Action:
1. Determine the correct filename:
   - If a date can be parsed from existing content or git history, use it.
   - Otherwise use today's date.
   - Kebab-case the title from the `# {Title}` heading.
2. Rename the file: `mv {old_path} {new_path}`
3. Update `file_path` for the re-validation step.

## Output

On success:
```
[retry-controller] REPAIRED — fixed checks: {R-numbers}. Re-validation required.
file_path: {path to repaired file}
```

On failure (cannot repair autonomously):
```
[retry-controller] UNRESOLVABLE — {check}: {reason why repair failed}
```

## Rules
- Only handle R2, R3, R4. Never touch R1 (AMBIGUOUS) — that belongs to the escalate controller.
- Do not re-run the full `requirement-confirm` agent — only repair the specific structural gap.
- If a repair produces an obviously incorrect result (e.g. placeholder content), flag it in the output but still signal REPAIRED so re-validation can surface the remaining issues.
- After repairing, always signal the main controller to re-validate rather than self-validating.
