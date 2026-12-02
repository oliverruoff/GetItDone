"""Read native Codex IDs scoped to CLI sessions and an exact working directory."""

import json
import os
import re
import sqlite3
import subprocess
from datetime import datetime
from pathlib import Path
from uuid import UUID

from app.agents.base import executable_path


def opencode_sessions(workdir):
    """Read native v2 chat metadata from the shared service, never guess latest."""
    executable = executable_path("opencode")
    if not executable:
        raise ValueError("OpenCode is unavailable.")
    cwd = Path(workdir).resolve()
    params = {"directory": str(cwd), "parentID": "null", "limit": "100", "order": "desc"}
    sessions = []
    for _ in range(10):
        # Separate CLI parameters avoid shell metacharacters in query URLs,
        # particularly when Windows launches OpenCode through an npm .cmd shim.
        arguments = [argument for key, value in params.items() for argument in ("--param", f"{key}={value}")]
        result = subprocess.run(
            [executable, "api", "session.list", *arguments],
            capture_output=True, text=True, encoding="utf-8", timeout=4,
            creationflags=0x08000000 if os.name == "nt" else 0,
        )
        if result.returncode:
            raise ValueError("OpenCode session history is currently unavailable.")
        payload = json.loads(result.stdout)
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
            raise ValueError("OpenCode returned an unsupported session list.")
        for session in payload["data"]:
            try:
                if session.get("parentID") or Path(session["location"]["directory"]).resolve() != cwd:
                    continue
                validate_native_id("opencode", session["id"])
                if not isinstance(session["time"]["created"], (int, float)):
                    continue
                sessions.append(session)
            except (KeyError, ValueError, TypeError, AttributeError, OSError):
                continue
        cursor = payload.get("cursor", {}).get("next")
        if not cursor:
            break
        params = {"cursor": cursor, "limit": "100"}
    return sessions

def validate_native_id(agent, value):
    if any(ord(c) < 32 for c in value) or value.startswith("-"):
        raise ValueError("Invalid native session ID.")
    if agent in ("codex", "claude", "pi"):
        if agent == "pi" and Path(value).is_absolute() and Path(value).is_file() and value.endswith(".jsonl"):
            return
        try:
            UUID(value)
        except ValueError as exc:
            raise ValueError("Enter the full UUID of the native session.") from exc
    if agent == "opencode" and not re.fullmatch(r"ses_[A-Za-z0-9]+", value):
        raise ValueError("OpenCode requires the full session ID (ses_…).")


def codex_sessions(workdir, started_at=None):
    root = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex")))
    try:
        if not Path(workdir).is_dir():
            return set()
        cwd = str(Path(workdir).resolve())
        start = datetime.fromisoformat(started_at).timestamp() if started_at else None
    except (OSError, ValueError, TypeError, AttributeError, RuntimeError, OverflowError):
        return set()
    result = set()

    def matches(created):
        return start is None or start - 2 <= created <= start + 120

    for database in root.glob("state_*.sqlite"):
        try:
            connection = sqlite3.connect(database.as_uri() + "?mode=ro", uri=True, timeout=0.1)
            try:
                for ident, created in connection.execute(
                    "SELECT id, created_at FROM threads WHERE cwd = ? AND source = 'cli'", (cwd,)
                ):
                    if isinstance(ident, str) and isinstance(created, (int, float)) and matches(created):
                        result.add(ident)
            finally:
                connection.close()
        except sqlite3.Error:
            continue
    for path in (root / "sessions").glob("**/*.jsonl"):
        try:
            with path.open() as stream:
                meta = json.loads(stream.readline())
            if not isinstance(meta, dict) or not isinstance(meta.get("payload"), dict):
                continue
            payload = meta["payload"]
            if (
                meta.get("type") == "session_meta"
                and str(Path(payload.get("cwd", "")).resolve()) == cwd
                and payload.get("source") == "cli"
                and matches(datetime.fromisoformat(payload["timestamp"].replace("Z", "+00:00")).timestamp())
            ):
                if isinstance(payload.get("id"), str):
                    result.add(payload["id"])
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RuntimeError, OverflowError):
            continue
    return result


def native_sessions(agent, workdir, started_at):
    if agent == "codex":
        return codex_sessions(workdir, started_at)
    try:
        if not Path(workdir).is_dir():
            return set()
        start = datetime.fromisoformat(started_at).timestamp()
        cwd = Path(workdir).resolve()
    except (OSError, ValueError, TypeError, AttributeError, RuntimeError, OverflowError):
        return set()
    if agent == "opencode":
        return {
            session["id"] for session in opencode_sessions(cwd)
            if start - 2 <= session["time"]["created"] / 1000 <= start + 120
        }
    if agent == "claude":
        root = Path(os.environ.get("CLAUDE_CONFIG_DIR", str(Path.home() / ".claude"))) / "projects"
    elif agent == "pi":
        root = Path(os.environ.get("PI_CODING_AGENT_DIR", str(Path.home() / ".pi/agent"))) / "sessions"
    else:
        return set()
    result = set()
    for path in root.glob("*/*.jsonl"):
        try:
            with path.open() as stream:
                for _, line in zip(range(20), stream):
                    entry = json.loads(line)
                    if not isinstance(entry, dict):
                        continue
                    if Path(entry.get("cwd", "")).resolve() != cwd or not entry.get("timestamp"):
                        continue
                    created = datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00")).timestamp()
                    if start - 2 <= created <= start + 120:
                        ident = entry.get("sessionId") if agent == "claude" else entry.get("id")
                        if isinstance(ident, str) and ident and (agent == "claude" or entry.get("type") == "session"):
                            result.add(ident)
                    break
        except (OSError, ValueError, TypeError, AttributeError, RuntimeError, OverflowError):
            continue
    return result
