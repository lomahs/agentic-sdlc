---
name: requirement-clarify
description: Use when a requirement has AMBIGUOUS points that require the user to make a decision before the requirement can be completed
---

# Requirement Clarify

## Purpose
Ask the user to resolve AMBIGUOUS unclear points, one at a time.

## Input
One or more AMBIGUOUS gaps (from `requirement-classify` or escalated from `requirement-research`).

## Process
For each gap, ask the user one targeted question. Wait for the answer before asking the next.

## Question Format
Be specific. Include context so the user understands why the decision matters.

Good: "Should the export feature be available to all users, or only admins? This determines whether we add a role check on the export endpoint."

Bad: "Who can use the export feature?"

## Output
Map each gap to its answer:

```
GAP: {original unclear point text, verbatim}
ANSWER: {user's answer, verbatim}
```

## Rules
- One question at a time — ask only the first unresolved gap. Do not read or mention remaining gaps until the current one is answered.
- Never interpret or assume the answer — record it verbatim.
- If the user's answer introduces a new unclear point, report it as a new gap:
  ```
  NEW_GAP: {newly surfaced unclear point}
  ```
  Return immediately when a NEW_GAP is found. The caller re-classifies the new gap and re-enters this skill with the updated list.
- After all gaps are answered, return all GAP/ANSWER pairs together.
