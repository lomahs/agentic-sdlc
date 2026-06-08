#!/usr/bin/env python3
"""PreToolUse hook (matcher: Task) — the SDLC phase-order hard gate.

Reads the PreToolUse payload from stdin. If the Task being launched is an
`sdlc-<phase>` subagent, it refuses (exit code 2) to start that phase unless the
prerequisite phase is approved and its artifact exists on disk. Otherwise it
marks the phase in_progress and allows the launch (exit 0).

Non-SDLC Task launches and any payload it can't parse are allowed through.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sdlc_state as st  # noqa: E402


def deny(reason: str) -> None:
    sys.stderr.write(reason + "\n")
    sys.exit(2)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)  # nothing to gate

    tool_input = payload.get("tool_input", {}) or {}
    subagent = tool_input.get("subagent_type", "") or ""
    if not subagent.startswith("sdlc-"):
        sys.exit(0)  # not a phase agent

    phase = subagent[len("sdlc-"):]
    if phase not in st.PHASES:
        sys.exit(0)

    slug = st.active_slug()
    if not slug:
        deny("SDLC gate: no active work item. Run `/sdlc start \"<title>\"` first.")

    state = st.load_state(slug)
    if state is None:
        deny(f"SDLC gate: state.json missing for active item '{slug}'.")

    prereq = st.prerequisite(phase)
    if prereq is not None:
        pre = state["phases"].get(prereq, {})
        artifact = pre.get("artifact")
        artifact_ok = bool(artifact) and (st.project_dir() / artifact).exists()
        if pre.get("status") != "approved" or not artifact_ok:
            st.log_event(
                slug, "gate_denied", phase=phase, prerequisite=prereq,
                prereq_status=pre.get("status"),
            )
            deny(
                f"SDLC gate: cannot start `{phase}` for '{slug}'. "
                f"Prerequisite phase `{prereq}` must be approved with its artifact written first "
                f"(current status: {pre.get('status')}). "
                f"Use the orchestrator's end-of-phase approval gate before advancing."
            )

    # Allowed: record that the phase is now running.
    state["current_phase"] = phase
    state["phases"][phase]["status"] = "in_progress"
    st.save_state(slug, state)
    st.log_event(slug, "phase_started", phase=phase, subagent=subagent)
    sys.exit(0)


if __name__ == "__main__":
    main()
