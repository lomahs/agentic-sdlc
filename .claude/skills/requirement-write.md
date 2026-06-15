---
name: requirement-write
description: Use when all unclear points in a requirement are resolved and you need to produce the final structured docs/requirements/{name}.md
---

# Requirement Write

## Purpose
Produce the final structured requirement document once all gaps are resolved.

## Input
- Title
- Resolved problem statement
- Acceptance criteria (final, incorporating all clarifications)
- Assumptions list (from `requirement-research` FINDING outputs, with sources)
- Open questions list (any gaps that could not be resolved — should be empty on clean runs)

## Output File
Write to: `docs/requirements/{kebab-case-title}.md`

Title to filename conversion: "User Data Export" → `user-data-export.md`

Create the directory if it does not exist:
```bash
mkdir -p docs/requirements
```

## File Format

```markdown
# {Title}

## Problem Statement
{What problem this solves and why it matters}

## Acceptance Criteria
- [ ] {concrete, testable criterion}
- [ ] ...

## Assumptions
- [RESEARCH] {what was discovered autonomously and treated as fact} — source: {file path or URL}
- ...

## Open Questions
- [UNRESOLVED] {anything that could not be resolved}
```

## Rules
- Every acceptance criterion must be testable. Not "the UI is good" but "the export button is disabled while the download is in progress".
- If Open Questions is empty, omit the section entirely — do not include an empty section.
- Sources on Assumptions are mandatory — omit the assumption entirely if no source is available.
- After writing the file, confirm by printing: `Written: docs/requirements/{filename}.md`
