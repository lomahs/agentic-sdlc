---
name: requirement-validator
description: Validates a requirement document produced by the requirement-confirm agent. A document is VALID when it has no unresolved ambiguous questions.
---

# Requirement Validator

## Purpose
Check that a requirement `.md` file is complete and ready for implementation — meaning all ambiguous questions have been answered.

## Input
- `file_path`: path to the requirement document (e.g. `docs/requirements/2026-06-15.user-data-export.md`)

## Validation Rules

Each required check is tagged with a failure type so the controller can route correctly:
- **AMBIGUOUS** — requires human input to resolve
- **TECHNICAL** — can be fixed by retrying or repairing the document structure

### REQUIRED — must all pass for VALID status

| # | Failure type | Rule | How to check |
|---|--------------|------|--------------|
| R1 | AMBIGUOUS | No unanswered open questions | Open Questions section must have zero `- [ ]` items |
| R2 | TECHNICAL | Required sections present | File must contain `## Input`, `## Expectation`, `## History` |
| R3 | TECHNICAL | Acceptance criteria non-empty | `### Acceptance Criteria` must have at least one criterion |
| R4 | TECHNICAL | Filename format correct | Filename must match `YYYY-MM-DD.{kebab-name}.md` |

### WARNINGS — do not block VALID, but should be flagged

| # | Rule | How to check |
|---|------|--------------|
| W1 | History matches resolved questions | Every `- [x]` item in Open Questions should have a matching row in the History table |
| W2 | No empty Assumptions section | If `## Assumptions` is present it must have at least one entry |
| W3 | Input section non-empty | `## Input` must not be blank |

## Validation Process

1. Read the file at `file_path`.
2. Check R1: grep for `- [ ]` inside the `## Open Questions` section. Any match → FAIL R1 (AMBIGUOUS).
3. Check R2: verify each required section header exists. Missing any → FAIL R2 (TECHNICAL).
4. Check R3: verify at least one criterion line under `### Acceptance Criteria`. None found → FAIL R3 (TECHNICAL).
5. Check R4: verify the filename against regex `^\d{4}-\d{2}-\d{2}\..+\.md$`. No match → FAIL R4 (TECHNICAL).
6. Check W1–W3 and collect warnings.
7. Produce the validation report.

## Output Format

```
VALIDATION REPORT
File: {file_path}
Status: VALID | INVALID

CHECKS:
  [PASS|FAIL:AMBIGUOUS] R1 — No unanswered open questions
  [PASS|FAIL:TECHNICAL] R2 — Required sections present
  [PASS|FAIL:TECHNICAL] R3 — Acceptance criteria non-empty
  [PASS|FAIL:TECHNICAL] R4 — Filename format correct

FAILURES:
  AMBIGUOUS: R1 (if failed)
  TECHNICAL: R2, R3, R4 (whichever failed)

WARNINGS:
  [WARN] W1 — {details} (if triggered)
  [WARN] W2 — {details} (if triggered)
  [WARN] W3 — {details} (if triggered)

SUMMARY:
  {One sentence. Either "Document is ready for implementation." or "Document has N failing check(s): {R-numbers}."}
```

## Status Definition

- **VALID**: all R-checks pass. Notify the user that the document is ready for implementation. Stop.
- **INVALID**: one or more R-checks fail. Route using the `FAILURES` block:

| Failure types present | Action |
|-----------------------|--------|
| TECHNICAL only | Invoke `.claude/harness/controller/requirement.retry.controller.md` |
| AMBIGUOUS only | Invoke `.claude/harness/controller/requirement.escalate.controller.md` |
| Both | Invoke retry controller first; once TECHNICAL checks pass, invoke escalate controller |

After each controller completes, re-run this validator on the updated file. Repeat until VALID or a controller returns `UNRESOLVABLE`.

## Rules
- R1 is the primary check — a document with any `- [ ]` in Open Questions is always INVALID regardless of other checks.
- If `## Open Questions` section is absent entirely, R1 passes (no unanswered questions).
- Report every failing check; do not stop at the first failure.
- A document can fail both AMBIGUOUS and TECHNICAL checks simultaneously — handle TECHNICAL first.
- Warnings are always reported when triggered, even on VALID documents.
- Maximum 3 retry cycles for TECHNICAL failures before surfacing as UNRESOLVABLE.
