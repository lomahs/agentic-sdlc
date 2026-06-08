#!/usr/bin/env python3
"""SDLC logging — works two ways.

1. As a PostToolUse hook (matcher: Task): reads the payload from stdin and, if a
   phase subagent ran, appends a `phase_ran` event to the active item's
   log.jsonl. Never blocks (always exit 0).

2. As a CLI used by the orchestrator and phase agents to record decisions:

       python3 .claude/hooks/sdlc_log.py <slug> <event> [key=value ...]
       python3 .claude/hooks/sdlc_log.py <slug> <event> --json '{"a": 1}'

   Values in key=value pairs are parsed as JSON when possible, else kept as
   strings. Common events: decision, open_question, human_approval,
   phase_approved, phase_produced, note.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sdlc_state as st  # noqa: E402


def run_as_hook() -> None:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    tool_input = payload.get("tool_input", {}) or {}
    subagent = tool_input.get("subagent_type", "") or ""
    if subagent.startswith("sdlc-"):
        slug = st.active_slug()
        if slug:
            phase = subagent[len("sdlc-"):]
            st.log_event(slug, "phase_ran", phase=phase, subagent=subagent)
    sys.exit(0)


def run_as_cli(argv: list[str]) -> None:
    slug, event = argv[0], argv[1]
    fields: dict = {}
    rest = argv[2:]
    if rest and rest[0] == "--json":
        fields = json.loads(rest[1])
    else:
        for pair in rest:
            if "=" not in pair:
                continue
            key, raw = pair.split("=", 1)
            try:
                fields[key] = json.loads(raw)
            except (json.JSONDecodeError, ValueError):
                fields[key] = raw
    st.log_event(slug, event, **fields)


def main() -> None:
    # No positional args -> treat stdin as a hook payload.
    if len(sys.argv) < 3:
        run_as_hook()
    else:
        run_as_cli(sys.argv[1:])


if __name__ == "__main__":
    main()
