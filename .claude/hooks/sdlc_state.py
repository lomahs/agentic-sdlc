"""Shared state helpers for the agentic SDLC kit.

The three hooks (gate, guard, log) and the orchestrator skill all read/write the
same on-disk state. Everything lives under the project root:

    .sdlc/active            -> text file holding the active work-item slug
    .sdlc/<slug>/state.json -> phase status + approvals
    .sdlc/<slug>/log.jsonl  -> append-only event log

This module has no third-party dependencies (stdlib only) so the hooks run
anywhere python3 is available.
"""

from __future__ import annotations

import datetime
import json
import os
from pathlib import Path

# Canonical phase order. The gate hook derives prerequisites from this list.
PHASES = ["requirements", "design", "plan", "implement", "test", "review"]


def project_dir() -> Path:
    """Project root. Hooks get CLAUDE_PROJECT_DIR; fall back to cwd."""
    return Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()))


def sdlc_dir() -> Path:
    return project_dir() / ".sdlc"


def now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def active_slug() -> str | None:
    f = sdlc_dir() / "active"
    if f.exists():
        slug = f.read_text(encoding="utf-8").strip()
        return slug or None
    return None


def item_dir(slug: str) -> Path:
    return sdlc_dir() / slug


def state_path(slug: str) -> Path:
    return item_dir(slug) / "state.json"


def log_path(slug: str) -> Path:
    return item_dir(slug) / "log.jsonl"


def load_state(slug: str) -> dict | None:
    p = state_path(slug)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def save_state(slug: str, state: dict) -> None:
    p = state_path(slug)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def new_state(slug: str, title: str) -> dict:
    phases = {name: {"status": "pending", "artifact": None, "approved_at": None} for name in PHASES}
    return {
        "slug": slug,
        "title": title,
        "current_phase": PHASES[0],
        "created_at": now_iso(),
        "phases": phases,
    }


def prerequisite(phase: str) -> str | None:
    """The phase that must be approved before `phase` may start."""
    if phase not in PHASES:
        return None
    idx = PHASES.index(phase)
    return PHASES[idx - 1] if idx > 0 else None


def log_event(slug: str, event: str, **fields) -> None:
    """Append one JSON event to the work item's log.jsonl."""
    entry = {"ts": now_iso(), "event": event, "slug": slug}
    entry.update(fields)
    p = log_path(slug)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
