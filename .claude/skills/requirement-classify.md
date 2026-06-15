---
name: requirement-classify
description: Use when you have a list of unclear requirement points and need to decide which to research autonomously vs escalate to the user
---

# Requirement Classify

## Purpose
Label each unclear point as TECHNICAL or AMBIGUOUS.

## Definitions

**TECHNICAL** — Can be resolved by reading code, docs, APIs, or running commands.
Examples:
- "Which API endpoint handles user auth?" → read codebase
- "Does the DB support JSON columns?" → check schema or docs
- "What version of Node is required?" → check package.json

**AMBIGUOUS** — Requires a human decision about intent, priority, or scope.
Examples:
- "Should this feature be opt-in or enabled by default?" → business decision
- "Which user roles can access this?" → product decision
- "What should happen when the file is corrupt?" → undefined behavior

## Input
A numbered list of unclear points (from `requirement-parse`) plus the full requirement context.

## Output Format
For each unclear point, return:

```
1. {original unclear point}
   LABEL: TECHNICAL | AMBIGUOUS
   REASON: {one sentence why}
```

## Rules
- When in doubt, label TECHNICAL first — attempt research before escalating.
- Only label AMBIGUOUS when no amount of code reading can resolve it.
- Include the original unclear point text verbatim — do not paraphrase.
- Preserve the original numbering from the input list.
