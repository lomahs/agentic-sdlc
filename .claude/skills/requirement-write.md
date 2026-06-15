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
```

## Context

Working directory: /Users/lomahs/lomahs/Coding/agentic-sdlc

This is the final step (Step 4) in the `requirement-confirm` agent's workflow. It is only invoked when all unclear points from `requirement-classify` have been resolved — either by `requirement-research` (producing Assumptions) or `requirement-clarify` (producing user answers incorporated into the main sections).

Key design decisions:
- Testable acceptance criteria rule prevents vague, unverifiable criteria from slipping through
- Empty Open Questions section is omitted (not shown as empty) to keep the output clean
- Sources on Assumptions maintain the audit trail established in `requirement-research`
- The "Written: ..." confirmation gives the agent a signal that the file was actually created

## Steps

1. Write the file using the Write tool
2. Verify: `cat .claude/skills/requirement-write.md`
3. Commit: `git add .claude/skills/requirement-write.md && git commit -m "feat: add requirement-write skill"`
4. Self-review and report back

## Report Format

- **Status:** DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
- Files changed
- Commit SHA
- Self-review findings
