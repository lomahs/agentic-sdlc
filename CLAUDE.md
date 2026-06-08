# CLAUDE.md

Guidance for Claude Code when working in this repository.

## What this project is

An **agentic SDLC kit** — a Claude Code–native system that drives a software task through six
lifecycle phases, one subagent per phase, with hard phase-order gates, mandatory human
approval, and a full audit log. It is built entirely from Claude Code primitives (subagents,
a skill, hooks); there is no separate server or runtime.

```
requirements → design → plan → implement → test → review
```

User-facing entry point: `/sdlc start "<title>"` (also `status`, `list`, `switch`, `next`).

## Architecture (read before changing anything)

The orchestrator runs in the **main thread** and owns ALL human interaction. Phase agents run
as **non-interactive subagents** (via `Task`) — they cannot call `AskUserQuestion`, so they
surface uncertainty as an `open_questions` list and the orchestrator resolves it with the human
and re-dispatches. This split is the core invariant; preserve it.

| Component | File | Role |
|---|---|---|
| Orchestrator | `.claude/skills/sdlc/SKILL.md` | Drives the phase loop; owns every human gate. |
| Phase agents | `.claude/agents/sdlc-*.md` | Six subagents; each writes one artifact, never guesses. |
| Gate hook | `.claude/hooks/sdlc_gate.py` | `PreToolUse`/`Task` — blocks a phase until its prerequisite is approved on disk. |
| Guard hook | `.claude/hooks/sdlc_guard.py` | `PreToolUse`/`Bash` — blocks destructive/outward ops until a human approves. |
| Log hook | `.claude/hooks/sdlc_log.py` | `PostToolUse`/`Task` + decision-logging CLI. |
| Admin CLI | `.claude/hooks/sdlc_admin.py` | start/status/list/switch/produced/approve verbs. |
| State helper | `.claude/hooks/sdlc_state.py` | Shared stdlib-only state + logging library. |

Hooks are wired in `.claude/settings.json`.

## Runtime data (not source)

```
.sdlc/active             # active work-item slug
.sdlc/<slug>/state.json  # phase status + approvals
.sdlc/<slug>/log.jsonl   # append-only audit log
docs/sdlc/<slug>/*.md    # per-phase artifacts written by agents
```

`.sdlc/` is transient state; `docs/sdlc/` holds the human-readable artifacts. Do not hand-edit
`state.json` — always go through `sdlc_admin.py`.

## Conventions

- **Hooks are Python 3, stdlib only** — no third-party deps (no `jq`, no pip). Keep it that way
  so the kit runs anywhere `python3` exists.
- Target Python **3.9** compatibility: any module using `X | Y` annotations must start with
  `from __future__ import annotations` (see `sdlc_state.py`, `sdlc_admin.py`).
- Hooks **block by exiting with code 2** and printing the reason to stderr (most version-robust
  deny mechanism). Exit 0 to allow.
- Hooks read the project root from `$CLAUDE_PROJECT_DIR` (falling back to cwd) so the kit is
  portable across projects without edits.
- The canonical phase list is `PHASES` in `sdlc_state.py`; the gate derives prerequisites from
  it. Changing phases means editing that list **and** mirroring it in the orchestrator + agents.
- Destructive-op patterns live in `PATTERNS` in `sdlc_guard.py`.

## Testing changes

No test framework — verify hooks directly by piping sample payloads and asserting exit codes,
e.g.:

```bash
export CLAUDE_PROJECT_DIR="$PWD"
echo '{"tool_input":{"subagent_type":"sdlc-implement"}}' | python3 .claude/hooks/sdlc_gate.py; echo $?
```

After editing any hook, run `python3 -m py_compile .claude/hooks/*.py` and re-validate
`.claude/settings.json` is parseable JSON. Clean up test work items with `rm -r` (note: `rm -rf`
is blocked by the guard hook).

## Gotchas

- The guard hook is **live in this repo**, so your own Bash commands for `git commit/push`,
  `rm -rf`, `gh pr create`, etc. will be blocked — that's expected; get human approval first.
- Subagents inherit the same hooks, so destructive ops are gated inside phase agents too.
