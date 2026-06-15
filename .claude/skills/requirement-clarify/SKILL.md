---
name: requirement-clarify
description: Use when a requirement has AMBIGUOUS points that require the user to make a decision before the requirement can be completed
---

# Requirement Clarify

## Purpose
Ask the user to resolve one AMBIGUOUS unclear point, then return the answer so the caller can log it to the file.

## Input
- One AMBIGUOUS gap (question text)
- `file_path`: the path of the current requirement draft file (for reference — the **caller** handles writing, not this skill)

## Process
Ask the user one targeted question. Wait for the answer.

## Question Format
Be specific. Include context so the user understands why the decision matters.

Good: "Should the export feature be available to all users, or only admins? This determines whether we add a role check on the export endpoint."

Bad: "Who can use the export feature?"

## Output

```
GAP: {original unclear point text, verbatim}
ANSWER: {user's answer, verbatim}
```

If the user's answer introduces a new unclear point:
```
GAP: {original unclear point text, verbatim}
ANSWER: {user's answer, verbatim}
NEW_GAP: {newly surfaced unclear point}
```

## Rules
- One question per invocation — do not ask about other gaps.
- Never interpret or assume the answer — record it verbatim.
- If the user's answer introduces a new unclear point, append `NEW_GAP` and return immediately. The caller re-classifies the new gap.
- This skill only returns the GAP/ANSWER/NEW_GAP — the **caller (requirement-confirm agent)** is responsible for updating the file's Open Questions and History sections.
