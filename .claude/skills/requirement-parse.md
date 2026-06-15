---
name: requirement-parse
description: Use when receiving raw requirement input (memo, Jira ticket, freeform notes) to extract structured components before classification
---

# Requirement Parse

## Purpose
Extract structured components from raw requirement input.

## Input
Raw text: a memo, Jira ticket body, or freeform notes. May be noisy, incomplete, or informal.

## Process
Read the full input and extract:

1. **Title** — a short descriptive name (infer if not explicit)
2. **Problem Statement** — what problem this solves and why it matters (1-3 sentences)
3. **Draft Acceptance Criteria** — concrete, testable conditions for "done" (as bullet list)
4. **Unclear Points** — anything ambiguous, missing, contradictory, or technically unspecified

## Output Format

```
TITLE: {title}

PROBLEM STATEMENT:
{problem statement}

DRAFT ACCEPTANCE CRITERIA:
- {criterion}
- ...

UNCLEAR POINTS:
1. {unclear point description}
2. ...
```

## Rules
- Extract what is there — do not invent requirements.
- Unclear points must be specific: "what database to use" not "technical details".
- If nothing is unclear, return an empty UNCLEAR POINTS list.
