import json
import subprocess
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from app.agents.sessions import native_sessions, opencode_sessions


def chat(tmp_path, ident="ses_exact123", offset=1, **extra):
    created = datetime(2026, 12, 2, tzinfo=timezone.utc).timestamp() + offset
    return dict(id=ident, location={"directory": str(tmp_path)}, time={"created": created * 1000}, **extra)


def test_opencode_history_uses_exact_directory_utf8_and_pagination(tmp_path, monkeypatch):
    calls = []
    pages = [
        {"data": [chat(tmp_path, title="Änderung")], "cursor": {"next": "opaque cursor +/="}},
        {"data": [chat(tmp_path, "ses_second")], "cursor": {"next": None}},
    ]
    monkeypatch.setattr("app.agents.sessions.executable_path", lambda _: "opencode")

    def run(command, **kwargs):
        calls.append(command)
        assert kwargs["encoding"] == "utf-8"
        assert kwargs["timeout"] == 4
        return SimpleNamespace(returncode=0, stdout=json.dumps(pages.pop(0), ensure_ascii=False))

    monkeypatch.setattr("app.agents.sessions.subprocess.run", run)
    result = opencode_sessions(tmp_path)
    assert [entry["id"] for entry in result] == ["ses_exact123", "ses_second"]
    assert result[0]["title"] == "Änderung"
    assert calls[0][:3] == ["opencode", "api", "session.list"]
    assert calls[0][3::2] == ["--param"] * 4
    assert f"directory={tmp_path.resolve()}" in calls[0]
    assert "parentID=null" in calls[0]
    assert "cursor=opaque cursor +/=" in calls[1]


def test_opencode_discovery_filters_creation_time_directory_and_children(tmp_path, monkeypatch):
    entries = [chat(tmp_path), chat(tmp_path, "ses_old", -3), chat(tmp_path, "ses_late", 121),
               chat(tmp_path, "ses_child", parentID="ses_parent"),
               chat(tmp_path / "other", "ses_other"), {"id": "ses_malformed"},
               chat(tmp_path, "not-a-session")]
    monkeypatch.setattr("app.agents.sessions.executable_path", lambda _: "opencode")
    monkeypatch.setattr("app.agents.sessions.subprocess.run", lambda *args, **kwargs:
                        SimpleNamespace(returncode=0, stdout=json.dumps({"data": entries})))
    assert native_sessions("opencode", tmp_path, "2026-12-02T00:00:00+00:00") == {"ses_exact123"}


@pytest.mark.parametrize("failure", ["unavailable", "timeout", "malformed"])
def test_opencode_history_reports_failures(tmp_path, monkeypatch, failure):
    monkeypatch.setattr("app.agents.sessions.executable_path", lambda _: "opencode")

    def run(*args, **kwargs):
        if failure == "timeout":
            raise subprocess.TimeoutExpired("opencode", 4)
        return SimpleNamespace(returncode=int(failure == "unavailable"), stdout='{"data": null}')

    monkeypatch.setattr("app.agents.sessions.subprocess.run", run)
    with pytest.raises((ValueError, subprocess.TimeoutExpired)):
        opencode_sessions(tmp_path)
