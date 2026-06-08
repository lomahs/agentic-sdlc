# Agentic SDLC Kit

A Claude Code–native kit that drives a software task through the full lifecycle with one
agent per phase, a **harness** that guarantees phases run in order and produce the right
artifacts, **mandatory human decision points**, and a complete **audit log**.

```
requirements → design → plan → implement → test → review
```

## Quick start

```
/sdlc start "Add a logout button"
```

The orchestrator creates a tracked work item and walks it phase by phase, pausing for your
approval after each phase and whenever an agent hits something ambiguous.

Other commands: `/sdlc status`, `/sdlc list`, `/sdlc switch <slug>`, `/sdlc next`.

## How it works

| Piece | File(s) | Role |
|---|---|---|
| Orchestrator | `.claude/skills/sdlc/SKILL.md` | Runs in the main thread; owns **all** human gates; dispatches one phase agent at a time. |
| Phase agents | `.claude/agents/sdlc-*.md` | Six subagents, one per phase. Each writes its artifact and **never guesses** — unclear decisions come back as `open_questions`. |
| Gate hook | `.claude/hooks/sdlc_gate.py` | `PreToolUse` on `Task`. **Hard-blocks** a phase until its prerequisite is approved on disk. |
| Guard hook | `.claude/hooks/sdlc_guard.py` | `PreToolUse` on `Bash`. Blocks `git commit/push`, `rm -rf`, `gh pr create`, etc. until a human approves. |
| Log hook | `.claude/hooks/sdlc_log.py` | `PostToolUse` on `Task` (also a CLI). Appends events to the audit log. |
| Admin CLI | `.claude/hooks/sdlc_admin.py` | start / status / list / switch / produced / approve. |
| State helper | `.claude/hooks/sdlc_state.py` | Shared stdlib-only state + logging library. |

Hooks are wired in `.claude/settings.json`.

### Human decision points
- **End of every phase** — approve the artifact or request changes.
- **On any ambiguity** — agents stop and return questions; the orchestrator asks you.
- **Before implementation** — an explicit "Begin implementation?" confirmation, on top of the
  hard gate that requires an approved plan.
- **Before destructive/outward ops** — commits, pushes, deletes, and PRs are blocked until you
  approve.

### Files it creates per work item
```
.sdlc/active                 # active work-item slug
.sdlc/<slug>/state.json      # phase status + approvals (runtime state)
.sdlc/<slug>/log.jsonl       # append-only audit log
docs/sdlc/<slug>/            # requirements.md design.md plan.md
                             # implementation-notes.md test-report.md review.md
```

Inspect status any time with `/sdlc status` or read `.sdlc/<slug>/log.jsonl` directly.

## Requirements
- **Python 3** on `PATH` (the hooks are stdlib-only Python; no `jq`/pip needed).

## Using it in another project
Copy `.claude/skills/sdlc/`, `.claude/agents/sdlc-*.md`, and `.claude/hooks/sdlc_*.py` into the
target project's `.claude/`, and merge the `hooks` block from `.claude/settings.json`. The
hooks resolve paths from `$CLAUDE_PROJECT_DIR`, so no edits are needed. Consider adding
`.sdlc/` to `.gitignore` (runtime state) while committing `docs/sdlc/` (the artifacts).

## Customizing
- **Phase order / set:** edit `PHASES` in `.claude/hooks/sdlc_state.py` (the gate derives
  prerequisites from it) and mirror the change in the orchestrator and agents.
- **Destructive patterns:** edit `PATTERNS` in `.claude/hooks/sdlc_guard.py`.
