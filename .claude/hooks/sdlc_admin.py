#!/usr/bin/env python3
"""Admin CLI for the SDLC orchestrator skill.

Gives the main-thread orchestrator clean verbs to manage work-item state and the
audit log instead of hand-writing JSON. All commands operate relative to
$CLAUDE_PROJECT_DIR (or cwd).

    start "<title>"                 create item, set active, returns slug
    status [slug]                   print phase checklist + recent log
    list                            list all items (marks the active one)
    switch <slug>                   set the active item
    produced <phase> <path> [slug]  mark a phase's artifact written
    approve <phase> [slug]          mark a phase approved (artifact must exist)
    current [slug]                  print active slug + current phase

Exit code is non-zero on user-correctable errors (with a message on stderr).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sdlc_state as st  # noqa: E402


def fail(msg: str) -> None:
    sys.stderr.write(msg + "\n")
    sys.exit(1)


def slugify(title: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s or "item"


def _resolve_slug(maybe: str | None) -> str:
    slug = maybe or st.active_slug()
    if not slug:
        fail("No slug given and no active work item. Run `start \"<title>\"` first.")
    return slug


def cmd_start(args: list[str]) -> None:
    if not args:
        fail('Usage: start "<title>"')
    title = " ".join(args)
    slug = slugify(title)
    if st.state_path(slug).exists():
        fail(f"Work item '{slug}' already exists. Use `switch {slug}` or pick another title.")
    st.item_dir(slug).mkdir(parents=True, exist_ok=True)
    (st.project_dir() / "docs" / "sdlc" / slug).mkdir(parents=True, exist_ok=True)
    st.save_state(slug, st.new_state(slug, title))
    (st.sdlc_dir() / "active").write_text(slug, encoding="utf-8")
    st.log_event(slug, "created", title=title)
    print(slug)


def _render(slug: str) -> str:
    state = st.load_state(slug)
    if not state:
        fail(f"No state for '{slug}'.")
    marks = {"pending": "·", "in_progress": "▶", "produced": "○", "approved": "✓"}
    lines = [f"{slug}  —  {state['title']}  (current: {state['current_phase']})"]
    for ph in st.PHASES:
        info = state["phases"].get(ph, {})
        lines.append(f"  [{marks.get(info.get('status'), '?')}] {ph:<13} {info.get('status')}")
    return "\n".join(lines)


def cmd_status(args: list[str]) -> None:
    slug = _resolve_slug(args[0] if args else None)
    print(_render(slug))
    log = st.log_path(slug)
    if log.exists():
        recent = log.read_text(encoding="utf-8").splitlines()[-8:]
        print("\nrecent log:")
        for line in recent:
            print("  " + line)


def cmd_list(_args: list[str]) -> None:
    active = st.active_slug()
    base = st.sdlc_dir()
    if not base.exists():
        print("(no work items yet)")
        return
    for d in sorted(p for p in base.iterdir() if p.is_dir()):
        marker = "*" if d.name == active else " "
        state = st.load_state(d.name) or {}
        print(f"{marker} {d.name:<24} {state.get('current_phase', '?')}")


def cmd_switch(args: list[str]) -> None:
    if not args:
        fail("Usage: switch <slug>")
    slug = args[0]
    if not st.state_path(slug).exists():
        fail(f"No such work item '{slug}'.")
    (st.sdlc_dir() / "active").write_text(slug, encoding="utf-8")
    st.log_event(slug, "switched_active")
    print(f"active = {slug}")


def cmd_produced(args: list[str]) -> None:
    if len(args) < 2:
        fail("Usage: produced <phase> <artifact-path> [slug]")
    phase, path = args[0], args[1]
    slug = _resolve_slug(args[2] if len(args) > 2 else None)
    if phase not in st.PHASES:
        fail(f"Unknown phase '{phase}'.")
    state = st.load_state(slug)
    state["phases"][phase]["status"] = "produced"
    state["phases"][phase]["artifact"] = path
    st.save_state(slug, state)
    st.log_event(slug, "phase_produced", phase=phase, artifact=path)
    print(f"{slug}: {phase} produced -> {path}")


def cmd_approve(args: list[str]) -> None:
    if not args:
        fail("Usage: approve <phase> [slug]")
    phase = args[0]
    slug = _resolve_slug(args[1] if len(args) > 1 else None)
    if phase not in st.PHASES:
        fail(f"Unknown phase '{phase}'.")
    state = st.load_state(slug)
    info = state["phases"][phase]
    artifact = info.get("artifact")
    if not artifact or not (st.project_dir() / artifact).exists():
        fail(f"Cannot approve `{phase}`: its artifact is missing. Run `produced {phase} <path>` first.")
    info["status"] = "approved"
    info["approved_at"] = st.now_iso()
    st.save_state(slug, state)
    st.log_event(slug, "phase_approved", phase=phase, artifact=artifact)
    print(f"{slug}: {phase} approved")


def cmd_current(args: list[str]) -> None:
    slug = _resolve_slug(args[0] if args else None)
    state = st.load_state(slug)
    print(f"{slug} {state['current_phase']}")


COMMANDS = {
    "start": cmd_start, "status": cmd_status, "list": cmd_list, "switch": cmd_switch,
    "produced": cmd_produced, "approve": cmd_approve, "current": cmd_current,
}


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        fail("Commands: " + ", ".join(COMMANDS))
    COMMANDS[sys.argv[1]](sys.argv[2:])


if __name__ == "__main__":
    main()
