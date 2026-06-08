#!/usr/bin/env python3
"""PreToolUse hook (matcher: Bash) — destructive-op human gate.

Reads the PreToolUse payload from stdin. If the Bash command matches a
destructive / outward-facing pattern (commit, push, force-push, hard reset,
`rm -rf`, branch delete, PR/tag create), it refuses (exit code 2) with a reason
instructing Claude to obtain explicit human approval via AskUserQuestion in the
main thread before retrying. This makes the human gate a hard guarantee even
inside non-interactive phase subagents.

It runs alongside any other Bash PreToolUse hook (e.g. `rtk hook claude`).
"""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sdlc_state as st  # noqa: E402

# (label, compiled pattern) — matched against the raw command string.
PATTERNS = [
    ("git commit", re.compile(r"\bgit\s+commit\b")),
    ("git push", re.compile(r"\bgit\s+push\b")),
    ("git force-push", re.compile(r"\bgit\s+push\b.*(--force|-f)\b")),
    ("git reset --hard", re.compile(r"\bgit\s+reset\b.*--hard\b")),
    ("git branch -D", re.compile(r"\bgit\s+branch\s+-D\b")),
    ("git tag", re.compile(r"\bgit\s+tag\b")),
    ("rm -rf", re.compile(r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r)\b")),
    ("gh pr create", re.compile(r"\bgh\s+pr\s+create\b")),
    ("gh release", re.compile(r"\bgh\s+release\b")),
]


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    command = (payload.get("tool_input", {}) or {}).get("command", "") or ""
    if not command:
        sys.exit(0)

    for label, pattern in PATTERNS:
        if pattern.search(command):
            slug = st.active_slug()
            if slug:
                st.log_event(slug, "destructive_op_blocked", op=label, command=command)
            sys.stderr.write(
                f"SDLC guard: `{label}` is a destructive / outward-facing operation and "
                f"requires explicit human approval. Stop and ask the user via AskUserQuestion "
                f"in the main thread; only retry after they approve.\n"
            )
            sys.exit(2)

    sys.exit(0)


if __name__ == "__main__":
    main()
