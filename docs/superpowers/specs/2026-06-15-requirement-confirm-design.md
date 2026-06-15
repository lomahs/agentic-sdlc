# Requirement Confirm — Design Spec

**Date:** 2026-06-15
**Status:** Approved

---

## Overview

A project-local agent + skill set that transforms raw requirements (Jira tickets, memos, freeform notes) into a lightweight, structured `docs/requirements/{name}.md`. It also validates the input by classifying unclear points and resolving them — either autonomously (technical gaps) or by asking the user (business ambiguities).

---

## File Structure

```
agentic-sdlc/
└── .claude/
│   ├── agents/
│   │   └── requirement-confirm.md       # Orchestrating agent
│   └── skills/
│       ├── requirement-parse.md         # Extracts structure from raw input
│       ├── requirement-classify.md      # Labels unclear points: TECHNICAL vs AMBIGUOUS
│       ├── requirement-research.md      # Resolves TECHNICAL gaps via codebase/docs/tools
│       ├── requirement-clarify.md       # Asks user about AMBIGUOUS gaps
│       └── requirement-write.md         # Writes final {name}.md
└── docs/
    └── requirements/
        └── {name}.md                    # Output — one file per requirement
```

---

## Agent Workflow (`requirement-confirm`)

The agent is the orchestrator. It receives raw input and drives the full loop.

```
START
  │
  ▼
[invoke: requirement-parse]
  │  → title, problem statement, draft acceptance criteria, list of unclear points
  ▼
[invoke: requirement-classify]
  │  → each unclear point labeled TECHNICAL or AMBIGUOUS
  ▼
[loop: while unclear points remain]
  │
  ├─ TECHNICAL gap?
  │     → [invoke: requirement-research]
  │     → agent reads result
  │     → if ESCALATE_TO_USER: re-label as AMBIGUOUS
  │     → else: mark resolved, add to Assumptions
  │
  └─ AMBIGUOUS gap?
        → [invoke: requirement-clarify]
        → agent reads user answer
        → mark resolved
  │
  ▼ (re-classify after each research result — research may expose new ambiguities)
  │
  ▼ (all gaps resolved)
[invoke: requirement-write]
  │  → writes docs/requirements/{name}.md
  ▼
END
```

---

## Skills Contracts

### `requirement-parse`
- **Input:** Raw text (memo, Jira ticket body, freeform notes)
- **Responsibility:** Extract title, problem statement, draft acceptance criteria, and enumerate unclear points
- **Output:** Structured summary (title, problem, criteria draft, unclear points list)

### `requirement-classify`
- **Input:** List of unclear points + full requirement context
- **Responsibility:** Label each point as `TECHNICAL` (resolvable by reading code/docs/APIs) or `AMBIGUOUS` (requires human decision). Include brief reasoning per label.
- **Output:** Classified list with labels and reasoning

### `requirement-research`
- **Input:** One `TECHNICAL` gap + requirement context
- **Responsibility:** Search codebase, docs, and APIs autonomously using available tools (Read, Bash, WebSearch) to resolve the gap
- **Output:** Finding (concrete answer) OR `ESCALATE_TO_USER` if gap cannot be resolved autonomously
- **Rule:** Never guess. If research is inconclusive, escalate.

### `requirement-clarify`
- **Input:** One or more `AMBIGUOUS` gaps
- **Responsibility:** Ask the user targeted questions, one at a time. Wait for each answer before asking the next.
- **Output:** User answers mapped to each gap

### `requirement-write`
- **Input:** Title, resolved problem statement, acceptance criteria, assumptions (from research), open questions (any remaining unresolved)
- **Responsibility:** Produce the final lightweight `.md` at `docs/requirements/{name}.md`
- **Output:** Written file

---

## Output Format (`docs/requirements/{name}.md`)

```markdown
# {Requirement Title}

## Problem Statement
{What problem this solves and why it matters}

## Acceptance Criteria
- [ ] {concrete, testable criterion}
- [ ] ...

## Assumptions
- [RESEARCH] {what was discovered autonomously and treated as fact}
- ...

## Open Questions
- [UNRESOLVED] {anything that could not be resolved — rare, should be empty on clean runs}
```

---

## Decision Log

| Decision | Rationale |
|---|---|
| Agent-first, skills as tools | Agent owns workflow + decision-making; skills are single-purpose workers |
| Dynamic loop (not linear pipeline) | Research can expose new ambiguities — agent must re-classify after each resolution |
| Technical → autonomous, Ambiguous → user | Clean split: agents resolve facts, humans resolve intent |
| Lightweight output format | Downstream consumers are developers, not PMs — problem + criteria + assumptions is sufficient |
| Project-local scope | Specific to agentic-sdlc; not general enough for global install |
