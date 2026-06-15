# Requirement Confirm Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a project-local agent + 5 decomposed skills that transform raw requirements (memos, Jira tickets) into structured `docs/requirements/{name}.md` files, with autonomous resolution of technical gaps and user escalation for business ambiguities.

**Architecture:** One orchestrating agent (`requirement-confirm`) drives a dynamic loop, invoking single-purpose skills at each step. Technical unclear points are resolved autonomously via codebase/docs research; business ambiguities are escalated to the user one question at a time. The agent re-classifies after each research result to catch cascading ambiguities.

**Tech Stack:** Claude Code agents (`.claude/agents/`), Claude Code skills (`.claude/skills/`), Markdown output to `docs/requirements/`

---

## File Map

| Action | Path | Responsibility |
|---|---|---|
| Create | `.claude/agents/requirement-confirm.md` | Orchestrating agent with full workflow |
| Create | `.claude/skills/requirement-parse.md` | Extracts structure from raw input |
| Create | `.claude/skills/requirement-classify.md` | Labels unclear points TECHNICAL vs AMBIGUOUS |
| Create | `.claude/skills/requirement-research.md` | Resolves TECHNICAL gaps via tools |
| Create | `.claude/skills/requirement-clarify.md` | Asks user about AMBIGUOUS gaps |
| Create | `.claude/skills/requirement-write.md` | Produces final `{name}.md` |
| Create | `docs/requirements/.gitkeep` | Ensure output directory is tracked |

---

## Task 1: Directory Scaffold

**Files:**
- Create: `.claude/agents/` (directory)
- Create: `.claude/skills/` (directory)
- Create: `docs/requirements/` (directory)

- [ ] **Step 1: Create directories**

```bash
mkdir -p .claude/agents .claude/skills docs/requirements
touch docs/requirements/.gitkeep
```

- [ ] **Step 2: Verify**

```bash
ls .claude/
# Expected: agents/  settings.json  settings.local.json  skills/
ls docs/requirements/
# Expected: .gitkeep
```

- [ ] **Step 3: Commit**

```bash
git add docs/requirements/.gitkeep
git commit -m "feat: scaffold agent, skills, and requirements directories"
```

---

## Task 2: `requirement-parse` Skill

**Files:**
- Create: `.claude/skills/requirement-parse.md`

- [ ] **Step 1: Create the skill file**

Write `.claude/skills/requirement-parse.md`:

```markdown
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
```

- [ ] **Step 2: Verify the file was written**

```bash
cat .claude/skills/requirement-parse.md
# Expected: frontmatter with name and description, then skill content
```

- [ ] **Step 3: Manual smoke test**

Open a new Claude Code conversation. Paste this raw requirement and invoke the skill:

```
Raw input: "We need to add a way for users to export their data. It should be fast and support CSV."
```

Expected output contains: TITLE, PROBLEM STATEMENT, DRAFT ACCEPTANCE CRITERIA, UNCLEAR POINTS (at minimum: "which user roles can export?", "what data fields are included?", "what does fast mean?")

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/requirement-parse.md
git commit -m "feat: add requirement-parse skill"
```

---

## Task 3: `requirement-classify` Skill

**Files:**
- Create: `.claude/skills/requirement-classify.md`

- [ ] **Step 1: Create the skill file**

Write `.claude/skills/requirement-classify.md`:

```markdown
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

## Output Format
For each unclear point:

```
1. {original unclear point}
   LABEL: TECHNICAL | AMBIGUOUS
   REASON: {one sentence why}
```

## Rules
- When in doubt, label TECHNICAL first — attempt research before escalating.
- Only label AMBIGUOUS when no amount of code reading can resolve it.
```

- [ ] **Step 2: Verify the file was written**

```bash
cat .claude/skills/requirement-classify.md
# Expected: frontmatter + TECHNICAL/AMBIGUOUS definitions + output format
```

- [ ] **Step 3: Manual smoke test**

Invoke the skill with these unclear points:

```
1. What database does the project use?
2. Should export be available to all users or only admins?
3. Is there an existing CSV utility in the codebase?
4. What should happen if the user has no data to export?
```

Expected:
- Point 1 → TECHNICAL (check codebase/config)
- Point 2 → AMBIGUOUS (business/product decision)
- Point 3 → TECHNICAL (read codebase)
- Point 4 → AMBIGUOUS (undefined behavior = human decision)

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/requirement-classify.md
git commit -m "feat: add requirement-classify skill"
```

---

## Task 4: `requirement-research` Skill

**Files:**
- Create: `.claude/skills/requirement-research.md`

- [ ] **Step 1: Create the skill file**

Write `.claude/skills/requirement-research.md`:

```markdown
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

## Rules
- Never guess. If evidence is ambiguous or absent, return ESCALATE_TO_USER.
- One gap per invocation — do not research multiple gaps at once.
- Cite your source. A finding without a source is a guess.
```

- [ ] **Step 2: Verify the file was written**

```bash
cat .claude/skills/requirement-research.md
# Expected: frontmatter + FINDING/ESCALATE_TO_USER output formats + rules
```

- [ ] **Step 3: Manual smoke test**

Invoke the skill with:

```
Gap: "What database does the project use?"
Context: agentic-sdlc project
```

Expected: Claude searches `package.json`, config files, or README and returns a FINDING with source, OR returns ESCALATE_TO_USER if no evidence found.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/requirement-research.md
git commit -m "feat: add requirement-research skill"
```

---

## Task 5: `requirement-clarify` Skill

**Files:**
- Create: `.claude/skills/requirement-clarify.md`

- [ ] **Step 1: Create the skill file**

Write `.claude/skills/requirement-clarify.md`:

```markdown
---
name: requirement-clarify
description: Use when a requirement has AMBIGUOUS points that require the user to make a decision before the requirement can be completed
---

# Requirement Clarify

## Purpose
Ask the user to resolve AMBIGUOUS unclear points, one at a time.

## Input
One or more AMBIGUOUS gaps.

## Process
For each gap, ask the user one targeted question. Wait for the answer before asking the next.

## Question Format
Be specific. Include context so the user understands why the decision matters.

Good: "Should the export feature be available to all users, or only admins? This determines whether we add a role check on the export endpoint."

Bad: "Who can use the export feature?"

## Output
Map each gap to its answer:

```
GAP: {original unclear point}
ANSWER: {user's answer}
```

## Rules
- One question at a time — never ask all questions at once.
- Never interpret or assume the answer — record it verbatim.
- If the user's answer introduces a new unclear point, report it as a new gap for the agent to classify.
```

- [ ] **Step 2: Verify the file was written**

```bash
cat .claude/skills/requirement-clarify.md
# Expected: frontmatter + question format example (good vs bad) + one-at-a-time rule
```

- [ ] **Step 3: Manual smoke test**

Invoke the skill with two AMBIGUOUS gaps:

```
1. Should export be available to all users or only admins?
2. What should happen if the user has no data to export?
```

Expected: Claude asks only the first question and waits. After you answer, it asks the second. Returns GAP/ANSWER pairs.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/requirement-clarify.md
git commit -m "feat: add requirement-clarify skill"
```

---

## Task 6: `requirement-write` Skill

**Files:**
- Create: `.claude/skills/requirement-write.md`

- [ ] **Step 1: Create the skill file**

Write `.claude/skills/requirement-write.md`:

```markdown
---
name: requirement-write
description: Use when all unclear points in a requirement are resolved and you need to produce the final structured docs/requirements/{name}.md
---

# Requirement Write

## Purpose
Produce the final structured requirement document.

## Input
- Title
- Resolved problem statement
- Acceptance criteria (final)
- Assumptions list (from research findings, with sources)
- Open questions list (anything still unresolved — should be empty on clean runs)

## Output File
Write to: `docs/requirements/{kebab-case-title}.md`

Title to filename: "User Data Export" → `user-data-export.md`

## File Format

```markdown
# {Title}

## Problem Statement
{What problem this solves and why it matters}

## Acceptance Criteria
- [ ] {concrete, testable criterion}
- [ ] ...

## Assumptions
- [RESEARCH] {what was discovered autonomously and treated as fact} — source: {file/URL}
- ...

## Open Questions
- [UNRESOLVED] {anything that could not be resolved}
```

## Rules
- Every acceptance criterion must be testable. Not "the UI is good" but "the export button is disabled while the download is in progress".
- If Open Questions is empty, omit the section entirely.
- Create `docs/requirements/` directory if it does not exist: `mkdir -p docs/requirements`
- Confirm the file was written by printing its path.
```

- [ ] **Step 2: Verify the file was written**

```bash
cat .claude/skills/requirement-write.md
# Expected: frontmatter + output file path rule + file format template + testable criteria rule
```

- [ ] **Step 3: Manual smoke test**

Invoke the skill with sample resolved data:

```
Title: User Data Export
Problem: Users cannot currently export their data, blocking GDPR compliance requests.
Acceptance Criteria:
- Export button visible on account settings page
- CSV file downloaded within 3 seconds for accounts with < 10,000 records
- Export available to all authenticated users
Assumptions:
- [RESEARCH] Project uses PostgreSQL — source: docker-compose.yml line 12
Open Questions: (none)
```

Expected: file written at `docs/requirements/user-data-export.md` with correct format, Open Questions section omitted.

- [ ] **Step 4: Commit**

```bash
git add .claude/skills/requirement-write.md
git commit -m "feat: add requirement-write skill"
```

---

## Task 7: `requirement-confirm` Agent

**Files:**
- Create: `.claude/agents/requirement-confirm.md`

- [ ] **Step 1: Create the agent file**

Write `.claude/agents/requirement-confirm.md`:

```markdown
---
name: requirement-confirm
description: Use when you have a raw requirement (Jira ticket, memo, freeform notes) and need to produce a structured docs/requirements/{name}.md. Input can be raw text or a file path.
---

# Requirement Confirm Agent

## Purpose
Transform raw requirements into validated, structured `docs/requirements/{name}.md` files.

## Workflow

You are the orchestrator. Execute this loop exactly.

### Step 1: Parse
Invoke the `requirement-parse` skill.
Pass: full raw input text.
Collect: title, problem statement, draft acceptance criteria, list of unclear points.

### Step 2: Classify
Invoke the `requirement-classify` skill.
Pass: unclear points list + full requirement context.
Collect: each unclear point labeled TECHNICAL or AMBIGUOUS with reasoning.

### Step 3: Resolve Loop

While any unclear points remain unresolved, for each point:

**If TECHNICAL:**
1. Invoke the `requirement-research` skill. Pass: the gap + full requirement context.
2. If result is `ESCALATE_TO_USER`: re-label this point as AMBIGUOUS, add to queue.
3. If result is a FINDING: mark resolved, add to Assumptions list with source.
4. After each research result: invoke `requirement-classify` on any newly surfaced unclear points before continuing.

**If AMBIGUOUS:**
1. Invoke the `requirement-clarify` skill. Pass: the single gap.
2. Collect user answer. Mark gap resolved.
3. If answer introduces new unclear points: classify them before continuing.

### Step 4: Write
When all points are resolved:
Invoke the `requirement-write` skill.
Pass: title, final problem statement, acceptance criteria, assumptions, open questions.

## Rules
- Never guess on TECHNICAL gaps. If research is inconclusive, escalate to AMBIGUOUS.
- Never batch AMBIGUOUS questions. One at a time, wait for each answer.
- Always re-classify after research before moving to the next gap.
- Do not proceed to write until the unclear points list is empty.
```

- [ ] **Step 2: Verify the file was written**

```bash
cat .claude/agents/requirement-confirm.md
# Expected: frontmatter with name/description + 4-step workflow + rules section
```

- [ ] **Step 3: End-to-end smoke test**

In a new Claude Code conversation, invoke the `requirement-confirm` agent with:

```
Raw requirement: "Add a way for users to reset their password via email. The current auth system uses JWT. Should work on mobile too."
```

Expected sequence:
1. Agent invokes `requirement-parse` → extracts title, problem, criteria, unclear points
2. Agent invokes `requirement-classify` → labels "how does current email service work?" as TECHNICAL, "should reset link expire?" as AMBIGUOUS
3. Agent invokes `requirement-research` for TECHNICAL gaps → finds email config or escalates
4. Agent invokes `requirement-clarify` for AMBIGUOUS gaps → asks you one question at a time
5. Agent invokes `requirement-write` → produces `docs/requirements/password-reset-via-email.md`

- [ ] **Step 4: Commit**

```bash
git add .claude/agents/requirement-confirm.md
git commit -m "feat: add requirement-confirm orchestrating agent"
```

---

## Task 8: Final Verification

- [ ] **Step 1: Verify all files exist**

```bash
ls .claude/agents/
# Expected: requirement-confirm.md

ls .claude/skills/
# Expected: requirement-clarify.md  requirement-classify.md  requirement-parse.md  requirement-research.md  requirement-write.md

ls docs/requirements/
# Expected: .gitkeep (plus any .md files from smoke tests)
```

- [ ] **Step 2: Run full end-to-end with a realistic requirement**

Use this realistic input:

```
Jira ticket: [PROJ-42] Implement user activity log

We need to track what users do in the system for audit purposes. Legal wants 90-day retention. Should be searchable by date and user.
```

Verify:
- Agent classifies "where are logs stored currently?" as TECHNICAL
- Agent classifies "what actions count as user activity?" as AMBIGUOUS (asks you)
- Agent classifies "what does searchable mean — UI or API?" as AMBIGUOUS (asks you)
- Final file at `docs/requirements/user-activity-log.md` has all 4 sections correctly populated

- [ ] **Step 3: Commit final state**

```bash
git add -A
git commit -m "feat: complete requirement-confirm agent and skills"
```
