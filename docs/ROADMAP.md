# Agentic SDLC Kit — Upgrade Roadmap

A staged plan for evolving the kit. Items are grouped into three tiers by maturity, not strict
order. Each item lists **what / why / how (files) / effort / risk**. "Effort" is rough: S =
under an hour, M = a few hours, L = a day+.

Guardrails for every change below:
- Hooks stay **stdlib-only Python**, **3.9-compatible**, block via **exit 2**, resolve paths
  from `$CLAUDE_PROJECT_DIR`.
- The core invariant holds: **orchestrator owns human interaction; subagents stay
  non-interactive and surface `open_questions`.**
- After any hook change: `python3 -m py_compile .claude/hooks/*.py` + validate `settings.json`.

---

## Tier 1 — Hardening (do first; low risk, high value)

### 1.1 Work-item lifecycle commands — `abandon`, `delete`, `reopen`
- **What:** add verbs to `sdlc_admin.py` to close out or remove a work item, and to reopen an
  approved phase for changes.
- **Why:** today you can only `start`/`switch`; there's no clean way to drop an experiment or
  walk a phase back after review finds a problem.
- **How:** new commands in `sdlc_admin.py` (`abandon <slug>` → set a `status: abandoned` field +
  log; `delete <slug>` → remove `.sdlc/<slug>` and `docs/sdlc/<slug>` after a confirm flag;
  `reopen <phase> [slug]` → set phase back to `produced`/`in_progress`, which re-closes the gate
  for later phases). Mirror in the orchestrator's intent table.
- **Effort:** S · **Risk:** low (delete needs a `--yes` guard to avoid accidents).

### 1.2 Review → implement feedback loop
- **What:** a first-class "fix-first" path so a `review` verdict of *fix-first* loops back to
  `implement` with the findings, then re-runs `test` and `review`.
- **Why:** the agents support it conceptually but the orchestrator only describes re-dispatch
  loosely; make it an explicit, logged cycle.
- **How:** orchestrator: on *fix-first*, `reopen implement` (from 1.1), re-dispatch
  `sdlc-implement` with `review.md` as input, then re-walk test/review. Log a `rework` event with
  an iteration counter.
- **Effort:** M · **Risk:** low. Depends on 1.1.

### 1.3 Version control + ignore rules
- **What:** `git init`, a `.gitignore`, initial commit.
- **Why:** portability and history; `.sdlc/` is transient and shouldn't be committed.
- **How:** `.gitignore` with `.sdlc/` (keep `docs/sdlc/`). Commit the kit. (Remember the guard
  hook blocks `git commit` — approve it explicitly.)
- **Effort:** S · **Risk:** none.

### 1.4 Self-test script
- **What:** `.claude/hooks/selftest.sh` (or `tests/`) that runs the isolation + gate-progression
  checks used during the build and asserts exit codes.
- **Why:** make "after editing a hook, verify" a one-command habit instead of ad-hoc.
- **How:** script pipes sample payloads through each hook, drives a throwaway slug through all
  phases, asserts the out-of-order denial, cleans up with `rm -r`.
- **Effort:** M · **Risk:** none.

---

## Tier 2 — Capability (meaningful features; some design needed)

### 2.1 Phase configuration file
- **What:** move the phase list, prerequisites, and per-phase artifact names out of code into a
  `.claude/sdlc.config.json` (or `.toml`) read by `sdlc_state.py`.
- **Why:** today changing phases means editing `PHASES` *and* the orchestrator *and* the agents.
  A single source of truth makes the kit reconfigurable per project (e.g. add a `deliver` phase,
  or drop `review` for small teams).
- **How:** `sdlc_state.py` loads config (with the current hardcoded list as the default). The
  gate, admin, and log already derive from `PHASES`, so they get it for free. Orchestrator reads
  the same config to know phase order. Agents stay per-phase files but are listed in config.
- **Effort:** M · **Risk:** medium — keep a sane default so existing items don't break.

### 2.2 Deliver phase (merge / PR / changelog)
- **What:** an optional 7th phase using `superpowers:finishing-a-development-branch` to land the
  work (branch finish, PR, changelog entry) behind the destructive-op human gate.
- **Why:** closes the loop from "reviewed" to "shipped" within the same audit trail.
- **How:** new `sdlc-deliver.md` agent (tools incl. Bash for git/gh), added to the phase config
  (2.1). The guard hook already gates the actual commit/push/PR; the orchestrator presents the
  approval. Log the resulting branch/PR URL.
- **Effort:** M · **Risk:** medium — destructive surface; lean on existing guard + human gate.

### 2.3 Status dashboard / report
- **What:** `sdlc_admin.py report [slug]` that renders a Markdown summary: phase timeline from
  `log.jsonl`, decisions made, open questions resolved, time per phase, rework cycles.
- **Why:** turns the raw JSONL into something a human (or PR reviewer) can skim — the "logging to
  clarify status and decisions" goal, leveled up.
- **How:** new admin command aggregating `log.jsonl` events; optionally write to
  `docs/sdlc/<slug>/report.md`.
- **Effort:** M · **Risk:** low.

### 2.4 Resume / interruption safety
- **What:** make `/sdlc next` robust to a session ending mid-phase (e.g. `in_progress` with no
  artifact) — detect and offer to re-run vs. continue.
- **Why:** real sessions get interrupted; state should never strand a work item.
- **How:** orchestrator inspects `state.json` + artifact existence on resume and branches; add a
  `phase_aborted` log event when a re-run supersedes an incomplete attempt.
- **Effort:** M · **Risk:** low.

---

## Tier 3 — Ambitious (bigger bets; validate demand first)

### 3.1 Parallel sub-tasks within a phase
- **What:** allow `implement` to fan out independent sub-tasks via
  `superpowers:dispatching-parallel-agents`, then converge.
- **Why:** speed on large features. **Tension:** the gate model is strictly sequential per work
  item — parallelism must stay *within* a phase, not across phases.
- **How:** orchestrator-level only; the gate hook is unchanged (still one phase at a time). Track
  sub-task state in a `subtasks` array under the implement phase.
- **Effort:** L · **Risk:** high — concurrency + state correctness. Prototype behind a flag.

### 3.2 Metrics & analytics across work items
- **What:** aggregate across all `.sdlc/*/log.jsonl`: cycle time per phase, rework rate,
  most common open-question categories, gate-denial frequency.
- **Why:** process improvement — see where the SDLC actually slows down.
- **How:** new `sdlc_metrics.py` CLI; optional periodic run via the `/loop` or `/schedule` tools.
- **Effort:** L · **Risk:** low (read-only over existing logs).

### 3.3 Policy hooks (org-specific gates)
- **What:** pluggable extra gates — e.g. require a linked ticket ID before `implement`, or block
  `review` approval until tests are green in `test-report.md`.
- **Why:** encode team policy as enforcement, not convention.
- **How:** a `policies/` dir of small Python predicates the gate hook loads and runs; each returns
  allow/deny + reason. Keep them stdlib-only.
- **Effort:** L · **Risk:** medium — keep the default policy set empty so nothing breaks.

### 3.4 Packaging as a distributable plugin
- **What:** ship the kit as a Claude Code plugin/marketplace entry instead of copy-pasting
  `.claude/` files.
- **Why:** one-command install + updates across projects.
- **How:** follow the plugin manifest format used by the installed `superpowers`/`hookify`
  plugins; map skill/agents/hooks into the plugin layout.
- **Effort:** L · **Risk:** medium — depends on plugin packaging conventions.

---

## Suggested sequencing

1. **Tier 1 in full** (1.3 → 1.1 → 1.2 → 1.4) — makes the kit safe to iterate on and dogfood.
2. **2.1 (config file)** next — it's the unlock for cheap phase changes, then **2.2/2.3**.
3. Pick from **Tier 3** only after real usage shows which bet pays off (likely 3.2 or 3.3).

## Open questions to settle before Tier 2+
- Should phases be globally fixed or per-project configurable? (drives 2.1)
- Is "deliver" in scope, or do you stop at "reviewed" and merge manually? (drives 2.2)
- Single-repo tool or distributable plugin? (drives 3.4 and how config is stored)
