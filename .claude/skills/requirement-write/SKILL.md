---
name: requirement-write
description: Use to write the requirement document — either a DRAFT (open questions unanswered) or FINAL (all answers incorporated). Produces docs/requirements/YYYY-MM-DD.{name}.md.
---

# Requirement Write

## Purpose
Write or update the structured requirement document in one of two modes:
- **DRAFT** — initial file with all open questions listed as unanswered. Written before the user answers anything.
- **FINAL** — all answers incorporated into Expectation/Acceptance Criteria; History section preserved.

## Input
- `mode`: DRAFT or FINAL
- `date`: today's date in YYYY-MM-DD format
- `title`: short descriptive name
- `raw_input`: original raw requirement text (or summary if very long)
- `problem_statement`: what problem this solves and why it matters
- `acceptance_criteria`: list of concrete, testable conditions
- `assumptions`: list of `{finding, source}` from research
- `open_questions`: list of `{question, answer?}` — answer is empty string for DRAFT, filled for FINAL
- `history`: list of `{date, question, answer}` pairs — accumulated across all interactions

## Output File
Filename: `docs/requirements/{date}.{kebab-case-title}.md`

Example: title "User Data Export" on 2026-06-15 → `docs/requirements/2026-06-15.user-data-export.md`

Create directory if missing:
```bash
mkdir -p docs/requirements
```

If the file already exists (FINAL mode updating a DRAFT), overwrite it entirely — History section must be carried forward from input.

## File Format

Use the template at `.claude/skills/requirement-write/template.md` as the document structure.
Read that file to get the exact section layout before writing output.

### Section rules by mode

**DRAFT mode:**
- Open Questions: all questions listed with `- [ ]` (unchecked), no answers
- History: empty table body (keep the header row)
- Acceptance Criteria: best-effort draft — may be incomplete pending answers

**FINAL mode:**
- Open Questions: all questions marked `- [x]` with answer block beneath
- History: all Q&A pairs logged in chronological order
- Acceptance Criteria: fully updated incorporating all answers
- Assumptions: includes all research findings

## Rules
- Every acceptance criterion must be testable. Not "the UI is good" but "the export button is disabled while download is in progress".
- Sources on Assumptions are mandatory — omit the assumption if no source available.
- If Open Questions is empty (no ambiguous gaps), omit the section entirely in FINAL mode.
- If Assumptions is empty, omit the section entirely.
- History table header must always be present, even if empty in DRAFT.
- After writing, confirm by printing: `Written: docs/requirements/{filename}`
