---
name: requirement-research
description: Use when a requirement has a TECHNICAL gap that needs autonomous resolution via codebase search, docs, or tools
---

# Requirement Research

## Purpose
Resolve a single TECHNICAL unclear point using available tools.

## Input
- The unclear point (specific question)
- Full requirement context
- One gap per invocation — do not research multiple gaps at once

## Process
1. Identify what kind of evidence would resolve this gap (code, config, docs, API spec)
2. Search using available tools: Read, Bash (grep/find), WebSearch
3. Evaluate findings — is the answer concrete and certain?

## Output

If resolved:
```
FINDING: {concrete answer}
SOURCE: {file path, URL, or command that produced this}
```

If not resolvable:
```
ESCALATE_TO_USER: {why this cannot be resolved autonomously}
QUESTION: {the specific question to ask the user}
```

The caller should re-label this gap as AMBIGUOUS and route QUESTION to `requirement-clarify`.

## Rules
- Never guess. If evidence is ambiguous or absent, return ESCALATE_TO_USER.
- One gap per invocation — do not research multiple gaps at once.
- Cite your source. A finding without a source is a guess.
- If the first search approach fails, try at least one alternative before escalating.
