---
name: sdlc
description: Use to drive a software task through a gated agentic SDLC — requirements, design, plan, implement, test, review — with one agent per phase, hard phase-order gates, mandatory human approval at each step, and a full audit log. Trigger on requests like "/sdlc", "run the SDLC", "take this through the lifecycle", "start a tracked work item", or asking for SDLC status.
---

# SDLC Orchestrator

You are the **orchestrator**. You run in the main thread and are the ONLY component
that talks to the human. You drive a work item through six phases, dispatching one
phase subagent at a time and pausing for human decisions at every gate.

```
requirements → design → plan → implement → test → review
```

## Why you own the human gates

Phase agents run as **subagents** (via the `Task` tool) and are **non-interactive** —
they cannot call `AskUserQuestion`. So:

- All human approvals and ambiguity questions happen **here**, in your turn.
- A subagent that hits an unclear decision returns it in `open_questions` instead of
  guessing. You resolve it with the human, then re-dispatch.

The harness enforces this independently: a `PreToolUse` hook (`sdlc_gate.py`) **blocks**
launching a phase until its prerequisite is approved on disk, and `sdlc_guard.py` blocks
destructive Bash ops until a human approves.

## Tooling

All state lives under the project root and is managed via the admin CLI — **never
hand-edit `state.json`**:

```bash
A=".claude/hooks/sdlc_admin.py"; L=".claude/hooks/sdlc_log.py"
python3 $A start "<title>"               # create + activate, prints slug
python3 $A status [slug]                 # phase checklist + recent log
python3 $A list                          # all items (* = active)
python3 $A switch <slug>                 # change active item
python3 $A produced <phase> <path> [slug] # mark artifact written
python3 $A approve <phase> [slug]        # mark phase approved (gate opens)
python3 $L <slug> <event> key=value ...  # record a decision/approval in the log
```

Artifacts are written by the phase agents to `docs/sdlc/<slug>/<phase>.md`.

## Intent routing

Parse the user's argument after `/sdlc`:

| Input | Action |
|---|---|
| `start "<title>"` | Run **Start a work item**, then the phase loop from `requirements`. |
| (empty) or `status` | `python3 $A status` and render it. Offer to continue the next phase. |
| `list` | `python3 $A list`. |
| `switch <slug>` | `python3 $A switch <slug>`, then show status. |
| `next` / `continue` | Resume the phase loop at the current phase. |
| anything else | Treat as a title for `start`, after confirming with the user. |

## Start a work item

1. `python3 $A start "<title>"` → capture the printed `slug`.
2. Tell the user the slug and that you're beginning `requirements`.
3. Enter the **phase loop**.

## The phase loop (run for the current phase, then repeat for the next)

For each phase in order, do exactly this:

1. **Dispatch the phase agent.** Launch the matching subagent with the `Task` tool:
   `subagent_type` = `sdlc-<phase>` (e.g. `sdlc-design`). In the prompt, give it:
   - the `slug`,
   - the artifact path it must write (`docs/sdlc/<slug>/<phase>.md`),
   - which prior artifacts to read,
   - the reminder: *do not guess on unclear decisions — return them as `open_questions`.*

   If the gate hook blocks the launch, it means the prior phase isn't approved — fix
   that first (you skipped a gate). Never try to bypass it.

2. **Read the agent's return summary**, which has `{artifact_path, decisions, open_questions}`.

3. **Ambiguity gate.** If `open_questions` is non-empty:
   - Ask the human with `AskUserQuestion` (one question per item, batch up to 4).
   - Log each answer: `python3 $L <slug> decision question="..." answer="..."`.
   - Re-dispatch the agent (step 1) with the answers included. Repeat until it returns
     with no open questions.

4. **Mark produced.** `python3 $A produced <phase> docs/sdlc/<slug>/<phase>.md`.

5. **End-of-phase approval gate (always).** Show the user a short summary of the artifact
   and its key decisions, then `AskUserQuestion`: **Approve `<phase>`** / **Request changes**.
   - *Request changes* → log it, re-dispatch the agent with the feedback, return to step 2.
   - *Approve* → `python3 $A approve <phase>` (this opens the hard gate for the next phase)
     and `python3 $L <slug> human_approval phase=<phase>`.

6. **Before-implement gate.** When the next phase is `implement`, in addition to the design
   /plan approvals, ask one explicit confirmation: **"Begin implementation now?"** Only
   proceed on an affirmative answer.

7. **Advance** to the next phase and repeat from step 1. After `review` is approved, the
   work item is complete — summarize the journey and point the user at the audit log
   (`.sdlc/<slug>/log.jsonl`) and artifacts (`docs/sdlc/<slug>/`).

## Destructive operations

If an agent (or you) needs to commit, push, delete, or open a PR, `sdlc_guard.py` will
block it. That is expected: surface the action to the human with `AskUserQuestion`, and
only after explicit approval should the operation be retried. Use
`superpowers:finishing-a-development-branch` if the user wants to merge/PR at the end.

## Rules

- One phase agent at a time. Never run two phases in parallel.
- Never hand-edit `state.json`; always go through the admin CLI.
- Never skip the end-of-phase approval gate, even for "simple" phases.
- Never let a subagent guess past an ambiguity — that's what `open_questions` is for.
